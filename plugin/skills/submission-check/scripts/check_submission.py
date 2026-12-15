#!/usr/bin/env python3
"""Measure a journal submission package before it is uploaded.

Reads submission.json (the skill shows the format) and the files it lists, and
reports what can be measured: length, identifying strings in the text, the
document properties, links, file names and hidden content, leftovers such as
unresolved references, and whether the title, abstract, and word counts agree
from file to file. It changes nothing.

  PASS         the rule is met
  FAIL         the rule is broken
  REVIEW       a reader has to judge what was found
  NOT CHECKED  the check could not be made, which is never a pass

Exits 0 when nothing failed and every check was made, 1 otherwise, and 2 when
the configuration cannot be used. Standard library only, plus poppler
(pdfinfo, pdftotext, pdffonts, pdfimages) for PDF files.
"""

import argparse
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import unicodedata
import zipfile
import zlib
from pathlib import Path
from xml.etree import ElementTree

ORDER = ["FAIL", "NOT CHECKED", "REVIEW", "PASS"]
PARTS = ["text", "notes", "captions", "tables", "abstract", "references", "front", "appendix"]
WHOLE_BODY = {"text", "notes", "captions", "tables"}
ROLES = ["manuscript", "appendix", "title_page", "letter", "answers", "registration", "source", "count", "other"]
READERS = ["reviewers", "editors", "nobody"]
LIMITS = ["max_words", "max_abstract_words", "max_pages", "pages_not_counted"]
LISTS = ["files", "identity", "allowed", "must_not_name"]

ABSTRACT = re.compile(r"^[ \t]*(?:Abstract|A ?BSTRACT)\b[ \t:.—–-]*", re.M)
AFTER_ABSTRACT = re.compile(
    r"^[ \t]*(?:key ?words?\b|jel\b|word ?count\b|(?:1\.?|i\.)?[ \t]*introduction[ \t]*$)", re.I | re.M)
REFERENCES = re.compile(
    r"^[ \t]*(?:\d+\.?[ \t]+)?(?:references(?: cited)?|bibliography|works cited|literature cited|reference list)[ \t]*:?[ \t]*$",
    re.I | re.M)
APPENDIX = re.compile(r"^\W*(?:online |supplement\w* )?(?:appendi|supplement|supporting information)", re.I)
NOTES = re.compile(r"^[ \t]*(?:end ?)?notes[ \t]*$", re.I | re.M)
CAPTION = re.compile(r"^[ \t]*(?:figure|fig\.|table)[ \t]+[A-Z]{0,2}\.?\d+(?:\.\d+)*[ \t]*[.:—–|-]", re.I | re.M)

UNRESOLVED = re.compile(r"\?\?|[\[(;,]\s*\?\s*[\]),;]|Error! (?:Reference source|Bookmark) not (?:found|defined)")
DRAFTING = re.compile(r"\bTODO\b|\bTBD\b|\bFIXME\b|\bXX+\b|\[(?:CITE|REF|INSERT|CHECK|SOMETHING)\b[^\]]*\]|lorem ipsum")
MASKS = re.compile(
    r"author citation|\bredacted\b|(?:withheld|removed|omitted|blinded|anonymi[sz]ed) for (?:peer |blind |anonymous )?review"
    r"|\[(?:author|citation|name|institution|university)s?\b[^\]]{0,40}\]", re.I)
FIRST_PERSON = re.compile(
    r"\b(?:our|my) (?:own )?(?:previous|prior|earlier|recent|companion|other) (?:work|papers?|stud(?:y|ies)|articles?|research|book)"
    r"|\b(?:we|I) (?:previously|earlier|have elsewhere) \w+|\b(?:we|I) \w+ elsewhere\b|\belsewhere,? (?:we|I) ", re.I)
THANKS = re.compile(
    r"\b(?:we|I|the authors?) (?:would like to |gratefully )?(?:thank|acknowledge|am grateful|are grateful)"
    r"|^\s*acknowledge?ments?\b|\b(?:funded|supported) by (?:a |the )?(?:\w+ ){0,4}(?:grant|council|foundation)"
    r"|presented at (?:the )?(?:\d{4}|annual|APSA|MPSA|EPSA|ISA|SPSA|ECPR)", re.I | re.M)
HOSTS = re.compile(          # an OSF address inside a preprint DOI (10.312xx) is an ordinary reference
    r"(?<!10\.312\d\d/)(?:osf\.io|github\.com|[\w-]+\.github\.io|gitlab\.com|dataverse\.[\w.]+|zenodo\.org|figshare\.com|aspredicted\.org"
    r"|socialscienceregistry\.org|ssrn\.com|researchgate\.net|huggingface\.co|(?:drive|docs)\.google\.com|dropbox\.com)"
    r"/[\w./?=&%#~-]+", re.I)
JAMO = re.compile("[\u1100-\u11ff]")
HOME = re.compile(r"(?:/Users/|/home/|[A-Z]:\\{1,2}Users\\{1,2})(?!runner\b)[^/\\\s\"'<>()]{2,40}")
CITATION_KEY = re.compile(r"\bcite\.(?:\d+@)?[\w:.+-]+")
REFERENCE_MANAGER = re.compile(r"ADDIN (?:ZOTERO|EN\.CITE|Mendeley|CSL_CITATION)", re.I)
STATED = re.compile(r"word ?count\D{0,30}?(\d{1,3}(?:[, ]\d{3})+|\d{4,6})|(\d{1,3}(?:,\d{3})+|\d{4,6})[ -]words?\b", re.I)


def words(text):
    return [t for t in text.split() if any(c.isalnum() for c in t)]


def fold(text):
    """Lower case without accents, with the position of each character in the original."""
    out, where = [], []
    for i, ch in enumerate(text):
        for c in unicodedata.normalize("NFKD", ch).casefold():
            if unicodedata.category(c) not in ("Mn", "Sk"):
                out.append(c)
                where.append(i)
    return "".join(out), where


def squash(text):
    """Letters and digits only, so that spacing, hyphens, and quotation marks do not matter.
    Hangul is left out, because some PDFs give it back as loose letters in the wrong order."""
    return "".join(c for c in fold(text)[0] if c.isalnum() and not JAMO.match(c))


def flat(text):
    return " ".join(text.split())


def around(text, start, end, width=38):
    return "…" + flat(text[max(0, start - width):end + width]) + "…"


def local(element):
    return element.tag.rsplit("}", 1)[-1] if isinstance(element.tag, str) else ""


def attribute(element, name):
    return next((v for k, v in element.attrib.items() if k.rsplit("}", 1)[-1] == name), "")


def pages(numbers):
    """[3, 5, 6, 7] as "p. 3, 5–7"."""
    runs = []
    for n in numbers:
        if runs and n == runs[-1][1] + 1:
            runs[-1][1] = n
        else:
            runs.append([n, n])
    return "p. " + ", ".join(f"{a}–{b}" if b > a else str(a) for a, b in runs)


def unpacked(data):
    """The bytes of a file and of whatever is compressed inside it: PDF streams, which hold annotation
    authors, link targets, and the paths of included figures, and the members of a zip container, such
    as a workbook embedded in a Word file."""
    yield data
    if data.startswith(b"PK\3\4"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for info in z.infolist():
                    yield from unpacked(z.read(info))
        except (zipfile.BadZipFile, RuntimeError):
            pass
    for m in re.finditer(rb"stream\r?\n(.*?)endstream", data, re.S):
        try:
            yield zlib.decompressobj().decompress(m.group(1))
        except zlib.error:
            pass


def decoded(blob):
    """Bytes as text, and whether they are text at all."""
    plain = blob.replace(b"\0", b"")        # without the zero bytes, UTF-16 reads as plain text
    try:
        return plain.decode("utf-8"), True
    except UnicodeDecodeError:
        return plain.decode("latin-1"), False


class Unreadable(Exception):
    pass


class Document:
    """One file of the package: its text, and whatever else it carries."""

    def __init__(self, entry, base):
        self.path = (base / entry["path"]).resolve()
        self.name = self.path.name
        self.role = entry["role"]
        self.reviewers = entry.get("seen_by", "reviewers") == "reviewers"
        self.entry = entry
        self.pages = []          # text by page; a single item when the format has no fixed pages
        self.kept_hyphens = []   # the same pages with the hyphens at line ends left in
        self.page_count = None
        self.parts = {}          # words by part, when the format keeps the parts apart
        self.abstract = None
        self.abstract_closed = False   # True when a heading or keyword line marks where the abstract ends
        self.body = None         # words between the abstract and the references
        self.after = 0           # words from the reference heading on
        self.late = {}           # words from the page after the references where notes or exhibits begin
        self.properties = {}
        self.links = []
        self.hidden = {}         # label -> text that does not print
        self.changes = []        # authors of tracked changes
        self.comments = []       # authors of comments
        self.blobs = []          # (label, bytes) searched for identity and user paths
        self.pictures = ""       # where the raster images are
        self.notes = []          # (status, check, detail) found while reading
        self.unsearchable = []   # why some of the text cannot be searched
        self.data = self.path.read_bytes()
        suffix = self.path.suffix.lower()
        if suffix == ".pdf":
            self.read_pdf()
        elif suffix == ".docx":
            self.read_word()
        elif suffix in (".doc", ".odt", ".rtf", ".pages"):
            raise Unreadable(f"{suffix} files are not read; save a .docx or PDF copy")
        elif suffix == ".zip":
            self.read_zip()
        else:
            self.blobs = [("file", blob) for blob in unpacked(self.data)]
            if b"\0" in self.data[:4000]:
                self.notes.append(("NOT CHECKED", "text", "this format is not read; open the file and look"))
            else:
                self.pages = [unicodedata.normalize("NFKC", self.data.decode("utf-8", "replace"))]
                self.find_abstract()

    def count(self):
        if self.parts:
            return {k: v for k, v in self.parts.items() if v}
        if self.body is None:
            return {"all": len(words(self.text))}
        return {"abstract": len(words(self.abstract or "")), "before the references": self.body,
                "from the reference heading on": self.after}

    @property
    def text(self):
        return "\f\n".join(self.pages)      # a page starts a line, so a heading at its top is found

    # --- PDF ---------------------------------------------------------------
    def read_pdf(self):
        if not shutil.which("pdftotext") or not shutil.which("pdfinfo"):
            raise Unreadable("poppler is not installed (pdfinfo, pdftotext)")

        def run(*cmd):
            r = subprocess.run([*cmd], capture_output=True)
            if r.returncode:
                raise Unreadable(f"{cmd[0]}: {r.stderr.decode('utf-8', 'replace').strip()[:120]}")
            return r.stdout.decode("utf-8", "replace")

        for line in run("pdfinfo", "-enc", "UTF-8", str(self.path)).splitlines():
            key, _, value = line.partition(":")
            self.properties[key.strip()] = value.strip()
        self.page_count = int(self.properties.get("Pages") or 0)
        self.hidden["the XMP metadata"] = run("pdfinfo", "-meta", str(self.path))   # a second set of properties
        raw = run("pdftotext", "-enc", "UTF-8", str(self.path), "-").split("\f")[:self.page_count]
        self.pages = [self.clean(p) for p in raw]
        self.kept_hyphens = [re.sub(r"-\n\s*", "-", unicodedata.normalize("NFKC", p)) for p in raw]
        if len(words(self.text)) < 20 * max(1, self.page_count):
            self.notes.append(("NOT CHECKED", "text", "almost no text layer; the pages look like images, so read them"))
        if self.properties.get("Encrypted", "no").startswith("yes"):
            self.notes.append(("FAIL", "encryption", "the PDF is encrypted, so a submission system may not merge or print it"))
        if shutil.which("pdffonts"):
            rows = [r.split() for r in run("pdffonts", str(self.path)).splitlines()[2:]]
            loose = sorted({r[0] for r in rows if len(r) > 5 and r[-5] == "no"})
            unmapped = sorted({r[0] for r in rows if len(r) > 5 and r[-6].startswith("Identity") and r[-3] == "no"})
            if unmapped:
                self.unsearchable.append("text set in " + ", ".join(unmapped[:3]) + " has no Unicode map")
            self.notes.append(("REVIEW", "fonts", "not embedded: " + ", ".join(loose[:5])) if loose
                              else ("PASS", "fonts", "all embedded"))
        if shutil.which("pdfimages"):
            rows = [r.split() for r in run("pdfimages", "-list", str(self.path)).splitlines()[2:]]
            found = sorted({int(r[0]) for r in rows if r[2] == "image"})
            self.pictures = "on " + pages(found) if found else ""
        if JAMO.search(self.text):      # normalization has already joined every well-formed syllable
            self.unsearchable.append("Korean text comes out as loose letters")
        self.split()
        self.unpack()

    @staticmethod
    def clean(page):
        """Join words split at a line end, and drop the page number and any printed line numbers."""
        page = re.sub(r"(\w)[-\u00ad\u2010]\n\s*(\w)", r"\1\2", unicodedata.normalize("NFKC", page))
        lines = [l for l in page.splitlines() if l.strip()]
        numbers = [i for i, l in enumerate(lines) if re.fullmatch(r"\s*\d{1,4}\s*", l)]
        values = [int(lines[i]) for i in numbers]
        if sum(b - a == 1 for a, b in zip(values, values[1:])) < 10:     # no line numbering: only the first or last line can go
            numbers = [i for i in numbers if i in (0, len(lines) - 1)]
        return "\n".join(l for i, l in enumerate(lines) if i not in numbers)

    def find_abstract(self):
        text = self.text
        third = [m.start() for m in re.finditer("\f", text)][2:3]
        start = ABSTRACT.search(text, 0, third[0] if third else len(text))
        if not start:
            return 0
        marker = AFTER_ABSTRACT.search(text, start.end())
        page_end = text.find("\f", start.end())
        ends = [p for p in (marker.start() if marker else -1, page_end) if p > 0]
        if self.path.suffix.lower() != ".pdf":       # a text file: the abstract is one paragraph
            blank = re.compile(r"\n\s*\n").search(text, start.end() + 80)
            ends += [blank.start()] if blank else []
        end = min(ends) if ends else len(text)
        self.abstract = flat(text[start.end():end])
        self.abstract_closed = bool(marker) and end == marker.start()
        return end

    def split(self):
        text, begin = self.text, self.find_abstract()
        heads = [m.start() for m in REFERENCES.finditer(text, begin)]
        real = [h for h in heads if len(words(text[begin:h])) > 300] or heads[-1:]
        end = real[0] if real else len(text)
        self.body = len(words(text[begin:end]))
        self.after = len(words(text[end:]))
        for part, heading in (("notes", NOTES), ("exhibits", CAPTION)):
            first = heading.search(text, end)
            if first:
                self.late[part] = len(words(text[max(end, text.rfind("\f", end, first.start())):]))

    def unpack(self):
        self.blobs = [("PDF object", blob) for blob in unpacked(self.data)]
        kinds = set()
        for _, blob in self.blobs:
            self.links += [u.decode("latin-1") for u in re.findall(rb"/URI\s*\(((?:[^()\\]|\\.)*)\)", blob)]
            kinds.update(k.decode() for k in re.findall(
                rb"/Subtype\s*/(FreeText|Highlight|StrikeOut|Underline|Squiggly|Ink|Caret|Text)\b", blob))
        if kinds:
            self.notes.append(("FAIL" if self.reviewers else "REVIEW", "annotations",
                               "the PDF carries comments or markup: " + ", ".join(sorted(kinds))))
        if any(b"/EmbeddedFile" in blob for _, blob in self.blobs):
            self.notes.append(("REVIEW", "attachments", "the PDF has files attached to it"))

    # --- Word --------------------------------------------------------------
    def read_word(self):
        z = zipfile.ZipFile(self.path)
        names = z.namelist()

        def xml(name):
            return ElementTree.fromstring(z.read(name)) if name in names else ()

        styles = {}
        for s in xml("word/styles.xml"):
            if local(s) == "style":
                label = next((attribute(c, "val") for c in s if local(c) == "name"), "")
                styles[attribute(s, "styleId")] = label.lower()
        counts = dict.fromkeys(PARTS, 0)
        printed, hidden, fields, deleted, pictures = [], [], [], [], []

        def text_of(element, sink):
            name = local(element)
            if name in ("Fallback", "pPr", "del", "moveFrom", "delText", "instrText"):
                return
            if name == "r" and any(local(c) == "rPr" and any(local(x) == "vanish" and attribute(x, "val") not in ("0", "false")
                                                             for x in c) for c in element):
                hidden.extend(t.text or "" for t in element.iter() if local(t) == "t")
                return
            if name == "t":
                sink.append(element.text or "")
            elif name in ("tab", "br", "cr"):
                sink.append(" ")
            elif name == "noBreakHyphen":
                sink.append("-")
            for child in element:
                text_of(child, sink)
            if name == "p":
                sink.append("\n")

        def blocks(element):
            for child in element:
                if local(child) in ("p", "tbl"):
                    yield local(child), child
                elif local(child) not in ("sectPr",):
                    yield from blocks(child)

        body = next((e for e in xml("word/document.xml") if local(e) == "body"), None)
        if body is None:
            raise Unreadable("no document text inside the .docx file")
        part, rest, abstract = "front", "text", []      # rest: what a heading after the references returns to
        for kind, block in blocks(body):
            sink = []
            text_of(block, sink)
            text = unicodedata.normalize("NFKC", "".join(sink)).strip()
            printed.append(text)
            n = len(words(text))
            if kind == "tbl":
                counts["appendix" if part == "appendix" else "tables"] += n
                continue
            style = styles.get(next((attribute(s, "val") for p in block if local(p) == "pPr"
                                     for s in p if local(s) == "pStyle"), ""), "")
            heading = style.startswith("heading") or style == "title"
            lead = ABSTRACT.match(text)
            if REFERENCES.match(text):
                part = "references"
            elif part in ("front", "abstract") and (lead or (style.startswith("abstract") and "title" not in style)):
                part = "abstract"
                text = text[lead.end():] if lead else text
                n = len(words(text))
            elif part == "abstract" and (heading or AFTER_ABSTRACT.match(text)):
                part, self.abstract_closed = "text", True
            elif part == "front" and style.startswith("heading"):
                part = "text"
            elif heading and APPENDIX.match(text):
                part = rest = "appendix"
            elif part == "references" and heading:
                part = rest
            if part == "abstract":
                abstract.append(text)
            caption = part != "appendix" and (style == "caption" or CAPTION.match(text))
            counts["captions" if caption and part != "abstract" else part] += n
            breaks = any(local(e) == "br" and attribute(e, "type") == "page" or local(e) == "sectPr" for e in block.iter())
            if part == "abstract" and breaks and len(words(" ".join(abstract))) >= 30:
                part = "text"
        for name in ("word/footnotes.xml", "word/endnotes.xml"):
            for note in xml(name):
                if attribute(note, "type") in ("", "normal"):
                    sink = []
                    text_of(note, sink)
                    printed.append(unicodedata.normalize("NFKC", "".join(sink)).strip())
                    counts["notes"] += len(words(printed[-1]))
        for name in names:
            if re.fullmatch(r"word/(?:header|footer)\d*\.xml", name):
                sink = []
                text_of(xml(name), sink)
                printed.append(flat("".join(sink)))
        comments = []
        for name in names:
            if re.fullmatch(r"word/(?:document|footnotes|endnotes|header\d*|footer\d*)\.xml", name):
                for e in xml(name).iter():
                    if local(e) in ("ins", "del", "moveFrom", "moveTo") or local(e).endswith("PrChange"):
                        self.changes.append(attribute(e, "author") or "unnamed")
                    elif local(e) == "delText":
                        deleted.append(e.text or "")
                    elif local(e) == "instrText":
                        fields.append(e.text or "")
                    elif local(e) in ("docPr", "cNvPr"):       # Word fills these with the path of the picture
                        pictures += [attribute(e, "name"), attribute(e, "descr"), attribute(e, "title")]
            elif name == "word/comments.xml":
                for c in xml(name):
                    self.comments.append(attribute(c, "author") or "unnamed")
                    comments.append(flat(" ".join(t.text or "" for t in c.iter() if local(t) == "t")))
            elif name in ("docProps/core.xml", "docProps/app.xml", "docProps/custom.xml"):
                for e in xml(name).iter():
                    if (e.text or "").strip():
                        self.properties[attribute(e, "name") or local(e)] = e.text.strip()
            elif name.endswith(".rels"):
                self.links += [attribute(r, "Target") for r in xml(name) if attribute(r, "TargetMode") == "External"]
            if not re.match(r"word/(?:document|footnotes|endnotes|comments|header|footer|styles|theme|fontTable)|docProps/\w+\.xml", name):
                self.blobs += [(name, blob) for blob in unpacked(z.read(name))]
        self.hidden = {"deleted text": " ".join(deleted), "field codes": "".join(fields),
                       "hidden text": " ".join(hidden), "comments": " ".join(comments),
                       "the alt text or name of a picture": " ".join(pictures)}
        self.pages = ["\n".join(printed)]
        self.abstract = flat(" ".join(abstract)) or None
        self.parts = counts
        if flat(self.hidden["hidden text"]):
            self.notes.append(("REVIEW", "hidden text", around(flat(self.hidden["hidden text"]), 0, 60)))
        media = sum(n.startswith("word/media/") for n in names)
        self.pictures = f"{media} in the file" if media else ""
        if any(n.startswith("docProps/thumbnail") for n in names):
            self.notes.append(("REVIEW", "thumbnail", "the file stores a picture of its first page, which may be an older one"))
        if REFERENCE_MANAGER.search(self.hidden["field codes"]):
            self.notes.append(("REVIEW" if self.reviewers else "PASS", "reference manager",
                               "live citation fields can carry a library account and file paths; upload a copy with them unlinked"))

    def read_zip(self):
        z = zipfile.ZipFile(self.path)
        for info in z.infolist():
            if info.is_dir():
                continue
            self.blobs.append(("file name in the archive", info.filename.encode()))
            self.blobs += [(info.filename, blob) for blob in unpacked(z.read(info))]
            if info.filename.lower().endswith((".docx", ".zip")):
                self.notes.append(("NOT CHECKED", "archive", f"{info.filename} is packed inside; list it as a file of its own"))


class Check:
    def __init__(self, config, base):
        self.config, self.rows = config, []
        self.anonymous = config.get("anonymous_review", True)
        self.identity = [s for s in config.get("identity", []) if s.strip()]
        self.allowed = [re.compile(p, re.I) for p in config.get("allowed", [])]
        self.docs = []
        self.measured = None        # (words on the journal's basis, whether the count is exact)
        for entry in config["files"]:
            try:
                self.docs.append(Document(entry, base))
            except OSError as why:
                self.add("FAIL", entry["path"], "file", f"listed, but {why.strerror or why}")
            except (Unreadable, zipfile.BadZipFile, ElementTree.ParseError, RuntimeError) as why:
                self.add("NOT CHECKED", entry["path"], "file", f"could not be read: {why}")

    def add(self, status, name, check, detail):
        self.rows.append({"status": status, "file": name, "check": check, "detail": detail})

    def measure(self, n, exact):
        if exact or not self.measured:      # a bound from a PDF does not replace an exact count
            self.measured = (n, exact)

    def blank(self, text):
        """Remove what the authors have cleared, such as a third-person citation of their own work."""
        for pattern in self.allowed:
            text = pattern.sub(lambda m: " " * len(m.group()), text)
        return text

    def names_in(self, text, inside=False):
        """Identity strings in a text, each with a count and one example. Names match as whole words in
        prose. In an address, or everywhere with `inside`, a name of five letters or more also matches
        within a word, as in a user name or a web domain."""
        text = self.blank(flat(text))
        folded, where = fold(text)
        tight = folded.replace(" ", "")
        found = {}
        for s in self.identity:
            key = flat(fold(s)[0])
            if re.fullmatch(r"[^\W\d_]+(?:[ .'’-]+[^\W\d_]+)*\.?", key):
                name = re.escape(key)
                # a digit may follow: "Rivera1" is a name with an affiliation mark
                whole = rf"(?<![^\W\d_]){name}(?![^\W\d_])" if key.isascii() else name
                hits = list(re.finditer(whole, folded))
                if not hits and len(key) > 4:
                    hits = [h for h in re.finditer(name, folded)
                            if inside or re.search(r"[@/\\]|\w\.\w", self.token(folded, h.start()))]
                if hits:
                    found[s] = (len(hits), around(text, where[hits[0].start()], where[hits[0].end() - 1] + 1))
            elif key.replace(" ", "") in tight:       # an address or a number, which a line break may split
                key = key.replace(" ", "")
                at = tight.index(key)
                found[s] = (tight.count(key), around(tight, at, at + len(key), 24))
        return found

    @staticmethod
    def token(text, at):
        """The run of characters without spaces around a position."""
        end = text.find(" ", at)
        return text[text.rfind(" ", 0, at) + 1:end if end > 0 else len(text)]

    # --- the checks ----------------------------------------------------------
    def run(self):
        for d in self.docs:
            for status, check, detail in d.notes:
                self.add(status, d.name, check, detail)
            self.length(d)
            if d.role == "count":       # a scratch build that only supplies the word count
                continue
            self.leftovers(d)
            if d.reviewers and self.anonymous:
                self.anonymity(d)
        self.agreement()
        self.rows.sort(key=lambda r: ORDER.index(r["status"]))
        return self.rows

    def length(self, d):
        e = d.entry
        if e.get("max_words"):
            counts = set(e.get("counts", WHOLE_BODY))
            limit = e["max_words"]
            if d.body:          # a PDF, which gives an upper bound
                everything = counts & {"front", "appendix"}
                late = max(d.late.get("notes", 0) * ("notes" in counts),
                           d.late.get("exhibits", 0) * bool(counts & {"tables", "captions"}))
                opening = "abstract" in counts or not d.abstract_closed     # its page may hold the first paragraphs too
                n = (len(words(d.text)) if everything else
                     d.body + bool(opening) * len(words(d.abstract or "")) + (d.after if "references" in counts else late))
                self.measure(n, d.role == "count")
                excess = ["figure labels", "running heads", *sorted(WHOLE_BODY - counts)]
                excess += ["the abstract"] if d.abstract and (everything or opening) and "abstract" not in counts else []
                excess += ["all that follows the references"] if (everything or late) and "references" not in counts else []
                self.add("PASS" if n <= limit else "REVIEW", d.name, "word limit",
                         f"at most {n:,} of {limit:,}; a PDF cannot leave out " + ", ".join(excess))
            else:
                n = sum(d.parts.get(c, 0) for c in counts) if d.parts else len(words(d.text))
                if d.parts:
                    self.measure(n, True)
                basis = ", ".join(c for c in PARTS if c in counts) if d.parts else "every word"
                self.add("PASS" if 0 < n <= limit else "FAIL" if n else "NOT CHECKED", d.name, "word limit",
                         f"{n:,} of {limit:,}, counting {basis}" if n else "no text was found to count")
        if e.get("max_abstract_words"):
            limit, n = e["max_abstract_words"], len(words(d.abstract or ""))
            if not n:
                self.add("NOT CHECKED", d.name, "abstract", "no heading that reads Abstract was found")
            else:
                ends = words(d.abstract)
                status = "PASS" if n <= limit else "FAIL" if d.abstract_closed else "REVIEW"
                self.add(status, d.name, "abstract", f"{n} of {limit} words, from “{' '.join(ends[:4])}” to “{' '.join(ends[-4:])}”")
        if e.get("max_pages"):
            if d.page_count:
                n = d.page_count - e.get("pages_not_counted", 0)
                self.add("PASS" if n <= e["max_pages"] else "FAIL", d.name, "page limit",
                         f"{n} of {e['max_pages']}, with {e.get('pages_not_counted', 0)} of {d.page_count} pages not counted")
            else:
                self.add("NOT CHECKED", d.name, "page limit", "this format has no fixed pages; check the PDF made from it")

    def leftovers(self, d):
        text = self.blank(flat(d.text))
        for pattern, check, status in ((UNRESOLVED, "unresolved references", "FAIL"), (DRAFTING, "drafting marks", "REVIEW")):
            hits = list(pattern.finditer(text))
            if hits:
                self.add(status, d.name, check, f"{len(hits)}: " + around(text, hits[0].start(), hits[0].end()))
            elif d.pages and d.role in ("manuscript", "appendix"):
                self.add("PASS", d.name, check, "none")
        heads = [m.start() for m in REFERENCES.finditer(d.text)]
        before = self.blank(flat(d.text[:heads[-1]] if heads else d.text))
        for journal in self.config.get("must_not_name", []):
            hit = re.search(re.escape(journal), before, re.I)
            if hit:
                self.add("FAIL", d.name, "another journal named", around(before, hit.start(), hit.end()))
        if d.changes or d.comments:
            who = sorted({*d.changes, *d.comments})
            self.add("FAIL" if d.reviewers else "REVIEW", d.name, "tracked changes and comments",
                     f"{len(d.changes)} changes and {len(d.comments)} comments, by {', '.join(who[:4])}")
        elif d.parts:
            self.add("PASS", d.name, "tracked changes and comments", "none")

    def anonymity(self, d):
        if not self.identity:
            self.add("NOT CHECKED", d.name, "identity", "the configuration lists no identifying strings")
            return
        seen = set()        # each identity string is reported once, at the first place it turns up

        def report(status, check, found):
            for s, (n, example) in found.items():
                if s not in seen or status == "FAIL":
                    self.add(status, d.name, check, f"“{s}” {n}×: {example}")
                seen.add(s)

        printed = {}
        for texts in (d.pages, d.kept_hyphens):     # a hyphen at a line end may or may not belong to the word
            hits = {}
            for i, page in enumerate(texts, 1):
                for s, (n, example) in self.names_in(page).items():
                    count, first, where = hits.get(s, (0, example, []))
                    hits[s] = (count + n, first, [*where, i])
            for s, (n, first, where) in hits.items():
                if n > printed.get(s, (0,))[0]:
                    printed[s] = (n, f"{pages(where)} {first}" if d.page_count else first)
        report("FAIL", "identity in the text", printed)
        report("FAIL", "identity in the file name", self.names_in(re.sub(r"[_\-.]+", " ", d.name), inside=True))
        properties = "\n".join(f"{k}: {v}" for k, v in d.properties.items() if k != "File size")
        report("FAIL", "identity in the document properties", self.names_in(properties, inside=True))
        report("FAIL", "identity in a link", self.names_in("\n".join(d.links), inside=True))
        for label, text in d.hidden.items():
            report("REVIEW" if label == "field codes" else "FAIL", f"identity in {label}", self.names_in(text, inside=True))

        paths, keys, buried = set(), set(), {}
        for label, blob in [*d.blobs, *((k, v.encode()) for k, v in d.hidden.items())]:
            text, is_text = decoded(blob)
            paths.update(m.group() for m in HOME.finditer(text))
            keys.update(CITATION_KEY.findall(text))
            if label not in d.hidden and not (label == "file" and d.pages):
                for s, (n, example) in self.names_in(CITATION_KEY.sub(" ", text), inside=True).items():
                    if len(s) > 4 or (is_text and label != "PDF object"):   # short ones turn up in binary data by chance
                        count, first = buried.get(s, (0, f"{label} {re.sub('[^ -~…]+', '·', example)}"))
                        buried[s] = (count + n, first)
        report("REVIEW", "identity inside the file", buried)
        names = [n for n in map(squash, self.identity) if len(n) > 3]       # a Korean name squashes to nothing
        keys = sorted(k for k in keys if any(n in squash(k) for n in names))
        if keys:
            self.add("REVIEW", d.name, "citation keys", f"{', '.join(keys[:3])}: harmless where the work is cited openly, "
                                                        "but they name the author of a masked citation")
        if paths:
            self.add("REVIEW", d.name, "user folder in the file", ", ".join(sorted(paths)[:3]))
        if d.unsearchable and ("Unicode" in d.unsearchable[0] or not all(s.isascii() for s in self.identity)):
            self.add("NOT CHECKED", d.name, "identity", "; ".join(d.unsearchable) + ", so read those passages on the page")
        elif not seen:
            where = "text, file name, properties, links, or hidden content" if d.pages else "file name or the raw contents"
            self.add("PASS", d.name, "identity", f"none of {len(self.identity)} strings in the {where}")
        if d.pictures:
            self.add("REVIEW", d.name, "pictures", f"{d.pictures}; look for names, logos, and letterheads")

        wanted = self.config.get("author_property")
        for key in ("Author", "creator", "lastModifiedBy", "Company", "Manager"):
            value = d.properties.get(key, "")
            if wanted and d.role == "manuscript" and key == ("Author" if d.page_count else "creator"):
                self.add("PASS" if value.lower() == wanted.lower() else "FAIL", d.name, "author property",
                         f"“{value}”, and the journal asks for “{wanted}”")
            elif value and "anonym" not in value.lower():
                self.add("REVIEW", d.name, "author property", f"{key} is “{value}”")

        text = self.blank(flat(d.text))
        addresses = {m.group().rstrip(".") for m in HOSTS.finditer(" ".join(d.links) + " " + text)}
        if addresses:
            self.add("REVIEW", d.name, "registry and repository links",
                     "open each one signed out: " + ", ".join(sorted(addresses)))
        for pattern, check in ((FIRST_PERSON, "own work in the first person"), (MASKS, "masking phrases"),
                               (THANKS, "thanks, funding, or presentations")):
            hits = list(pattern.finditer(text))
            if hits:
                self.add("REVIEW", d.name, check, f"{len(hits)}: " + around(text, hits[0].start(), hits[0].end()))

    def agreement(self):
        """The same title, abstract, and word count in every file that carries them."""
        title = squash(self.config.get("title", ""))
        if not title:
            self.add("NOT CHECKED", "package", "title", "the configuration gives no title, or one in Korean, which is not compared")
        for d in self.docs:
            if title and d.role in ("manuscript", "appendix", "title_page", "letter", "answers"):
                ok = title in squash(" ".join(d.text.split()[:600]))
                self.add("PASS" if ok else "REVIEW" if d.role in ("letter", "answers") else "FAIL", d.name, "title",
                         "as configured" if ok else "the configured title is not on the opening pages")
        manuscript = next((d for d in self.docs if d.role == "manuscript"), None)
        if manuscript and manuscript.abstract:
            mine = words(manuscript.abstract)
            grams = [squash(" ".join(mine[i:i + 6])) for i in range(max(1, len(mine) - 5))]
            for d in self.docs:
                if d is manuscript or d.role == "count" or not d.pages:
                    continue
                if not any(grams):
                    self.add("NOT CHECKED", d.name, "abstract", "a Korean abstract is not compared; read the two side by side")
                    continue
                theirs = squash(d.text)
                missing = [i for i, g in enumerate(grams) if g not in theirs]
                if not missing:
                    self.add("PASS", d.name, "abstract", "same as in the manuscript")
                elif len(missing) < 0.5 * len(grams):       # a paraphrase in a letter shares far less
                    i = missing[0]
                    self.add("FAIL" if manuscript.abstract_closed else "REVIEW", d.name, "abstract",
                             f"differs from the manuscript's, first at “{' '.join(mine[i:i + 8])}”")
        stated, limits = [], {d.entry.get("max_words") for d in self.docs}
        for d in self.docs:
            if d.role in ("manuscript", "title_page", "letter", "answers"):
                opening = "\n".join(d.pages[:2]) if d.page_count else d.text
                if d.role == "manuscript" and not d.page_count:
                    opening = " ".join(opening.split()[:600])
                for m in STATED.finditer(opening):
                    n = int(re.sub(r"\D", "", m.group(1) or m.group(2)))
                    if n >= 1000 and n not in limits:
                        stated.append((d.name, n))
        if stated:
            numbers, listed = {n for _, n in stated}, ", ".join(f"{n:,} in {name}" for name, n in dict.fromkeys(stated))
            ok = len(numbers) == 1
            if self.measured:
                n, exact = self.measured
                ok = ok and (abs(max(numbers) - n) <= n / 100 if exact else max(numbers) <= n)
                listed += f"; measured {'' if exact else 'at most '}{n:,}"
            self.add("PASS" if ok else "REVIEW", "package", "stated word counts", listed)


def usable(config):
    """Stop on anything that would switch a check off without a word, such as a misspelled role."""
    def known(name, given, allowed):
        wrong = [str(g) for g in given if g not in allowed]
        if wrong:
            raise ValueError(f"{name} takes {', '.join(allowed)}, not {', '.join(wrong)}")

    known("the configuration", config, ["title", "anonymous_review", "author_property", *LISTS])
    for key in LISTS:
        if not isinstance(config.get(key, []), list):
            raise ValueError(f"{key} must be a list")
    if not config.get("files"):
        raise ValueError("no files listed")
    for entry in config["files"]:
        known("a file", entry, ["path", "role", "seen_by", "counts", *LIMITS])
        known("role", [entry.get("role", "an empty value")], ROLES)
        known("seen_by", [entry.get("seen_by", "reviewers")], READERS)
        known("counts", entry.get("counts", []), PARTS)
        for key in LIMITS:
            if not isinstance(entry.get(key, 0), int):
                raise ValueError(f"{key} must be a whole number")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("config", type=Path, help="submission.json; paths in it are relative to its folder")
    parser.add_argument("--json", action="store_true", help="print the rows as JSON")
    args = parser.parse_args()
    try:
        config = json.loads(args.config.read_text(encoding="utf-8"))
        usable(config)
        check = Check(config, args.config.resolve().parent)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, re.error) as why:
        print(f"cannot use {args.config}: {why}", file=sys.stderr)
        return 2
    rows = check.run()
    files = [{"file": d.name, "sha256": hashlib.sha256(d.data).hexdigest(), "pages": d.page_count, "words": d.count()}
             for d in check.docs]
    tally = {s: sum(r["status"] == s for r in rows) for s in ORDER}
    if args.json:
        print(json.dumps({"tally": tally, "files": files, "rows": rows}, indent=2, ensure_ascii=False))
    else:
        print(", ".join(f"{n} {s}" for s, n in tally.items()) + "\n")
        for r in rows:
            print(f"{r['status']:<12} {r['file']}  {r['check']}: {r['detail']}")
        print("\nFiles checked (sha256), with their words")
        for f in files:
            listed = ", ".join([f"{f['pages']} pp."] * bool(f["pages"]) + [f"{k} {v:,}" for k, v in f["words"].items()])
            print(f"  {f['sha256'][:16]}  {f['file']}: {listed}")
    return 1 if tally["FAIL"] or tally["NOT CHECKED"] else 0


if __name__ == "__main__":
    sys.exit(main())
