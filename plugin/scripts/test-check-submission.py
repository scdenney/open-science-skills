#!/usr/bin/env python3
"""Check the submission checker on small packages with one thing wrong at a time."""
from pathlib import Path
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / 'plugin/skills/submission-check/scripts/check_submission.py'
TWIN = ROOT / 'codex/submission-check/scripts/check_submission.py'
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
TITLE = 'Rules and Public Support'
ABSTRACT = ('Citizens judge how a policy is made as well as what it does and a survey experiment in four '
            'countries shows that each broken rule lowers support by about the same amount')
IDENTITY = ['Rivera', 'Example University', 'a.rivera@example.edu', 'G-2025/42']
BODY = 'The design asks people to compare two policies that differ in how they were made. ' * 30


def p(text, style='', extra=''):
    style = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ''
    return f'<w:p>{style}<w:r><w:t xml:space="preserve">{text}</w:t></w:r>{extra}</w:p>'


def word(body=BODY, extra='', abstract=ABSTRACT, creator='', members=None):
    """A manuscript with a title, abstract, text, caption, table, footnote, and reference list."""
    document = ''.join([
        p(TITLE, 'Title'), p('Abstract', 'Kop1'), p(abstract), p('Introduction', 'Kop1'), p(body), extra,
        p('Figure 1: Support by country', 'Caption'), f'<w:tbl><w:tr><w:tc>{p("one two three")}</w:tc></w:tr></w:tbl>',
        p('References', 'Kop1'), p('Smith, A. 2020. A Book. Press.')])
    files = {
        'word/document.xml': f'<w:document {W}><w:body>{document}<w:sectPr/></w:body></w:document>',
        'word/styles.xml': f'<w:styles {W}><w:style w:styleId="Kop1"><w:name w:val="heading 1"/></w:style>'
                           f'<w:style w:styleId="Title"><w:name w:val="Title"/></w:style>'
                           f'<w:style w:styleId="Caption"><w:name w:val="caption"/></w:style></w:styles>',
        'word/footnotes.xml': f'<w:footnotes {W}><w:footnote w:type="separator"><w:p/></w:footnote>'
                              f'<w:footnote w:id="2">{p("a note of five words")}</w:footnote></w:footnotes>',
        'docProps/core.xml': f'<c xmlns:dc="urn:dc"><dc:creator>{creator}</dc:creator></c>',
        **(members or {})}
    return files


def pdf(pages, info='', extra=b'', xmp=b''):
    """A PDF whose pages hold the given lines in an unembedded Helvetica. A line given as bytes is drawn as it stands."""
    objects = [b'<</Type/Catalog/Pages 2 0 R%s>>' % (b'/Metadata %d 0 R' % (5 + 2 * len(pages)) if xmp else b''),
               b'<</Type/Pages/Count %d/Kids[%s]>>' % (len(pages), b' '.join(b'%d 0 R' % (5 + 2 * i) for i in range(len(pages)))),
               b'<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>', f'<<{info}>>'.encode('latin-1')]
    for i, lines in enumerate(pages):
        drawn = b'BT /F1 9 Tf 40 780 Td 11 TL ' + b' '.join(
            l if isinstance(l, bytes) else b'(%s) Tj T*' % l.encode('latin-1').replace(b'(', rb'\(').replace(b')', rb'\)')
            for l in lines) + b' ET'
        packed = zlib.compress(drawn)
        objects += [b'<</Type/Page/Parent 2 0 R/MediaBox[0 0 595 842]/Resources<</Font<</F1 3 0 R>>>>/Contents %d 0 R>>' % (6 + 2 * i),
                    b'<</Length %d/Filter/FlateDecode>>stream\n%s\nendstream' % (len(packed), packed)]
    if xmp:
        objects.append(b'<</Type/Metadata/Subtype/XML/Length %d>>stream\n%s\nendstream' % (len(xmp), xmp))
    if extra:
        packed = zlib.compress(extra)
        objects.append(b'<</Length %d/Filter/FlateDecode>>stream\n%s\nendstream' % (len(packed), packed))
    out, at = b'%PDF-1.5\n', []
    for i, o in enumerate(objects, 1):
        at.append(len(out))
        out += b'%d 0 obj%s\nendobj\n' % (i, o)
    table = b''.join(b'%010d 00000 n \n' % a for a in at)
    return (out + b'xref\n0 %d\n0000000000 65535 f \n%strailer<</Size %d/Root 1 0 R/Info 4 0 R>>\nstartxref\n%d\n%%%%EOF'
            % (len(objects) + 1, table, len(objects) + 1, len(out)))


def packed(members):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, text in members.items():
            z.writestr(name, text)
    return buffer.getvalue()


def wrap(text, width=95):
    lines = ['']
    for w in text.split():
        if len(lines[-1]) + len(w) > width:
            lines.append('')
        lines[-1] = (lines[-1] + ' ' + w).strip()
    return lines


class Package(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def check(self, files, code=None, env=None, **config):
        """Write the files, run the checker, and return {(file, check): status} with the details."""
        entries = []
        for name, content, entry in files:
            target = self.root / name
            if isinstance(content, dict):
                with zipfile.ZipFile(target, 'w') as z:
                    for member, text in content.items():
                        z.writestr(member, text)
            elif content is not None:
                target.write_bytes(content if isinstance(content, bytes) else content.encode())
            entries.append({'path': name, **entry})
        config = {'title': TITLE, 'identity': IDENTITY, 'files': entries, **config}
        (self.root / 'submission.json').write_text(json.dumps(config))
        result = subprocess.run([sys.executable, str(SCRIPT), str(self.root / 'submission.json'), '--json'],
                                capture_output=True, text=True, env=env)
        self.assertIn(result.returncode, (0, 1), result.stderr)
        if code is not None:
            self.assertEqual(result.returncode, code, result.stdout)
        report = json.loads(result.stdout)
        rows, self.words = report['rows'], {f['file']: f['words'] for f in report['files']}
        self.details = {(r['file'], r['check']): r['detail'] for r in rows}
        return {(r['file'], r['check']): r['status'] for r in rows}


class Word(Package):
    ENTRY = {'role': 'manuscript', 'seen_by': 'reviewers'}

    def one(self, content, entry=None, **kw):
        found = self.check([('m.docx', content, {**self.ENTRY, **(entry or {})})], **kw)
        return {check: status for (_, check), status in found.items()}

    def test_twins_match(self):
        self.assertEqual(SCRIPT.read_bytes(), TWIN.read_bytes())

    def test_clean_manuscript_passes_and_parts_are_counted_apart(self):
        n = len(BODY.split()) + 1                      # the heading "Introduction" counts as text
        found = self.one(word(), {'max_words': n + 5, 'counts': ['text', 'notes'], 'max_abstract_words': 40}, code=0)
        self.assertEqual(set(found.values()), {'PASS'})
        self.assertEqual(self.words['m.docx'], {'text': n, 'notes': 5, 'captions': 5, 'tables': 3,
                                                'abstract': len(ABSTRACT.split()), 'references': 7, 'front': 4})

    def test_the_basis_decides_the_word_limit(self):
        n = len(BODY.split()) + 1
        self.assertEqual(self.one(word(), {'max_words': n + 5}, code=1)['word limit'], 'FAIL')

    def test_review_traces_fail_for_reviewers(self):
        change = '<w:ins w:author="A. Rivera"><w:r><w:t>new</w:t></w:r></w:ins><w:del w:author="A. Rivera"><w:r><w:delText>Example University</w:delText></w:r></w:del>'
        comment = {'word/comments.xml': f'<w:comments {W}><w:comment w:author="B">{p("Ask Rivera")}</w:comment></w:comments>'}
        found = self.one(word(extra=p('More.', extra=change), members=comment), code=1)
        self.assertEqual(found['tracked changes and comments'], 'FAIL')
        self.assertIn('2 changes and 1 comments', self.details['m.docx', 'tracked changes and comments'])
        self.assertEqual(found['identity in deleted text'], 'FAIL')
        self.assertEqual(found['identity in comments'], 'FAIL')

    def test_properties_links_and_hidden_text(self):
        hidden = ('<w:r><w:rPr><w:vanish/></w:rPr><w:t>by A. Rivera</w:t></w:r>'
                  '<w:r><w:docPr name="Picture 1" descr="/Users/arivera/Example University/fig.png"/></w:r>')
        rels = ('<r><Relationship TargetMode="External" Target="file:///C:/Users/arivera/Normal.dotm"/>'
                '<Relationship TargetMode="External" Target="mailto:a.rivera@example.edu"/></r>')
        found = self.one(word(creator='Ana Rivera', extra=p('More.', extra=hidden),
                              members={'word/_rels/settings.xml.rels': rels}), code=1)
        self.assertEqual(found['identity in the document properties'], 'FAIL')
        self.assertEqual(found['identity in hidden text'], 'FAIL')
        self.assertEqual(found['identity in a link'], 'FAIL')
        self.assertEqual(found['identity in the alt text or name of a picture'], 'FAIL')
        self.assertEqual(found['user folder in the file'], 'REVIEW')

    def test_live_citation_fields_are_flagged(self):
        field = '<w:r><w:instrText>ADDIN ZOTERO_ITEM CSL_CITATION {"uris":["http://zotero.org/users/123/items/A"]}</w:instrText></w:r>'
        self.assertEqual(self.one(word(extra=p('More.', extra=field)), code=0)['reference manager'], 'REVIEW')

    def test_own_work_in_the_third_person_can_be_cleared(self):
        cited = word(body=BODY + 'Rivera (2021) finds the same.')
        self.assertEqual(self.one(cited, code=1)['identity in the text'], 'FAIL')
        self.assertEqual(self.one(cited, code=0, allowed=[r'Rivera \(2021\)'])['identity'], 'PASS')

    def test_accents_affiliation_marks_and_names_inside_words(self):
        self.assertEqual(self.one(word(body=BODY + 'Muñoz agrees.'), identity=['Munoz'])['identity in the text'], 'FAIL')
        self.assertEqual(self.one(word(body='Ana Rivera1 and B. ' + BODY))['identity in the text'], 'FAIL')
        self.assertEqual(self.one(word(body=BODY + 'A sleeve. A riverain town.'), identity=['Lee', 'River'])['identity'], 'PASS')

    def test_names_inside_user_names_and_domains(self):
        for text in ('See arivera.github.io for code.', 'Write to lab@mail.riveralab.edu.'):
            self.assertEqual(self.one(word(body=BODY + text), identity=['Rivera'])['identity in the text'], 'FAIL', text)

    def test_source_archives_are_searched(self):
        figure = pdf([['axis']], extra=b'/PTEX.FileName (/Users/arivera/fig.pdf)')
        for members in ({'main.tex': '% Rivera: cut this'}, {'fig.pdf': figure}):
            found = self.check([('source.zip', members, {'role': 'source'})])
            self.assertEqual(found['source.zip', 'identity inside the file'], 'REVIEW')
        found = self.check([('source.zip', {'old.docx': 'x'}, {'role': 'source'})], code=1)
        self.assertEqual(found['source.zip', 'archive'], 'NOT CHECKED')

    def test_short_names_in_source_comments(self):
        found = self.check([('source.zip', {'main.tex': '% Lee: cut this'}, {'role': 'source'})], identity=['Lee'])
        self.assertEqual(found['source.zip', 'identity inside the file'], 'REVIEW')

    def test_embedded_workbooks_and_pictures(self):
        workbook = packed({'docProps/core.xml': '<creator>Ana Rivera</creator>' * 9})
        self.assertNotIn(b'Rivera', workbook)
        found = self.one(word(members={'word/embeddings/Sheet1.xlsx': workbook, 'word/media/image1.png': 'x'}))
        self.assertEqual((found['identity inside the file'], found['pictures']), ('REVIEW', 'REVIEW'))

    def test_formats_that_are_not_read_are_not_passed(self):
        found = self.check([('figure.png', b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR', {'role': 'other'})], code=1)
        self.assertEqual(found['figure.png', 'text'], 'NOT CHECKED')

    def test_damaged_file_is_not_a_pass(self):
        self.assertEqual(self.one(b'not a zip', code=1)['file'], 'NOT CHECKED')

    def test_single_blind_review_skips_anonymity(self):
        found = self.one(word(creator='Ana Rivera', body=BODY + 'Rivera.'), code=0, anonymous_review=False)
        self.assertFalse([c for c in found if c.startswith('identity')])

    def test_no_identity_list_is_not_a_pass(self):
        self.assertEqual(self.one(word(), code=1, identity=[])['identity'], 'NOT CHECKED')


class Agreement(Package):
    def test_stale_copies_are_found(self):
        stale = ABSTRACT.replace('four countries', 'three countries')
        found = self.check([
            ('m.docx', word(), {'role': 'manuscript'}),
            ('answers.md', f'{TITLE}\n\nAbstract\n{stale}\n\nWord count: 9,970\n', {'role': 'answers', 'seen_by': 'nobody'}),
            ('letter.txt', f'{TITLE} has 9,967 words.', {'role': 'letter', 'seen_by': 'editors'}),
            ('title.txt', f'An Older Title\n\n{ABSTRACT}', {'role': 'title_page', 'seen_by': 'editors'})], code=1)
        self.assertEqual(found['answers.md', 'abstract'], 'FAIL')
        self.assertEqual(found['title.txt', 'abstract'], 'PASS')
        self.assertEqual(found['title.txt', 'title'], 'FAIL')
        self.assertNotIn(('letter.txt', 'abstract'), found)
        self.assertEqual(found['package', 'stated word counts'], 'REVIEW')

    def test_korean_is_not_passed_unread(self):
        files = [('m.docx', word(abstract='규칙을 어기면 정책에 대한 지지가 낮아진다 ' * 4), {'role': 'manuscript'}),
                 ('title.txt', f'{TITLE}\n\nA different summary.', {'role': 'title_page', 'seen_by': 'editors'})]
        self.assertEqual(self.check(files, code=1)['title.txt', 'abstract'], 'NOT CHECKED')
        self.assertEqual(self.check(files, code=1, title='규칙과 지지')['package', 'title'], 'NOT CHECKED')

    def test_stated_count_is_compared_with_the_measured_one(self):
        n = len(BODY.split()) + 11          # the heading, five words in the note, five in the caption
        for stated, status in ((n, 'PASS'), (n + 100, 'REVIEW')):
            stated = f'{TITLE}\nWord count: {stated + 1000:,}'
            found = self.check([('m.docx', word(body=BODY + 'word ' * 1000), {'role': 'manuscript', 'max_words': 9999, 'counts': ['text', 'notes', 'captions']}),
                                ('title.txt', stated, {'role': 'title_page', 'seen_by': 'editors'})])
            self.assertEqual(found['package', 'stated word counts'], status)

    def test_previous_journal_and_missing_file(self):
        found = self.check([('letter.txt', f'{TITLE}. Dear editors of the Journal of\nExamples,', {'role': 'letter', 'seen_by': 'editors'}),
                            ('gone.pdf', None, {'role': 'appendix'})], code=1, must_not_name=['Journal of Examples'])
        self.assertEqual(found['letter.txt', 'another journal named'], 'FAIL')
        self.assertEqual(found['gone.pdf', 'file'], 'FAIL')

    def test_bad_configuration_exits_2(self):
        path, good = self.root / 'submission.json', {'path': 'x', 'role': 'other'}
        for text, code in (
                ({'files': [good]}, 1), ('{', 2), ([], 2), ({'files': []}, 2), ({'files': ['x']}, 2),
                ({'files': [good], 'identity': 'Rivera'}, 2), ({'files': [good], 'identity': [42]}, 2),
                ({'files': [good], 'identities': ['Rivera']}, 2), ({'files': [{'path': 'x'}]}, 2),
                ({'files': [{**good, 'role': 'supplement'}]}, 2), ({'files': [{**good, 'seen_by': 'referees'}]}, 2),
                ({'files': [{**good, 'counts': ['words']}]}, 2), ({'files': [{**good, 'max_word': 9000}]}, 2),
                ({'files': [{**good, 'max_words': '9,000'}]}, 2)):
            path.write_text(text if isinstance(text, str) else json.dumps(text))
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
            self.assertEqual(result.returncode, code, (text, result.stderr))
            self.assertNotIn('Traceback', result.stderr)

    def test_missing_title_and_a_limit_on_plain_text(self):
        found = self.check([('summary.txt', 'one two three four', {'role': 'other', 'seen_by': 'editors', 'max_words': 3})],
                           code=1, title='')
        self.assertEqual(found['package', 'title'], 'NOT CHECKED')
        self.assertEqual(found['summary.txt', 'word limit'], 'FAIL')


@unittest.skipUnless(shutil.which('pdftotext'), 'poppler is not installed')
class Pdf(Package):
    FRONT = [TITLE, '', 'Abstract', *wrap(ABSTRACT), 'Keywords: rules', '']

    def one(self, content, entry=None, name='m.pdf', **kw):
        found = self.check([(name, content, {'role': 'manuscript', **(entry or {})})], **kw)
        return {check: status for (_, check), status in found.items()}

    def test_upper_bound_passes_and_excess_is_for_review(self):
        n = len(BODY.split())
        pages = [self.FRONT, wrap(BODY), ['References', 'Smith, A. 2020. A Book. Press.']]
        found = self.one(pdf(pages), {'max_words': n + 10, 'max_abstract_words': 40, 'max_pages': 2, 'pages_not_counted': 1}, code=0)
        self.assertEqual((found['word limit'], found['abstract'], found['page limit']), ('PASS', 'PASS', 'PASS'))
        self.assertEqual(self.words['m.pdf']['from the reference heading on'], 7)
        self.assertEqual(self.one(pdf(pages), {'max_words': n - 10})['word limit'], 'REVIEW')

    def test_the_upper_bound_holds_for_tables(self):
        n, numbers = len(BODY.split()), ['1999', '2004', '17', '230', 'last row']
        self.one(pdf([self.FRONT, [*wrap(BODY), *numbers], ['References', 'Smith.']]), {'max_words': 9999})
        self.assertIn(f'at most {n + 8:,}', self.details['m.pdf', 'word limit'])           # 2 keywords, 6 in the table
        self.one(pdf([self.FRONT, wrap(BODY), ['References', 'Smith.', 'Table 1: Late', *numbers]]), {'max_words': 9999})
        self.assertIn(f'at most {n + 13:,}', self.details['m.pdf', 'word limit'])

    def test_the_upper_bound_holds_for_notes_and_an_unmarked_abstract(self):
        n, a = len(BODY.split()), len(ABSTRACT.split())
        self.one(pdf([self.FRONT, wrap(BODY), ['References', 'Smith.', 'Notes', '1. A late note.']]), {'max_words': 9999})
        self.assertIn(f'at most {n + 9:,}', self.details['m.pdf', 'word limit'])           # 2 keywords, 7 from the references on
        self.one(pdf([self.FRONT, wrap(BODY), ['References', *['Smith.'] * 40], ['Table 1: Late', 'row']]), {'max_words': 9999})
        self.assertIn(f'at most {n + 6:,}', self.details['m.pdf', 'word limit'])           # not the 41 words of the list
        self.one(pdf([[TITLE, 'Abstract', *wrap(ABSTRACT), 'The first paragraph.'], wrap(BODY)]), {'max_words': 9999})
        self.assertIn(f'at most {n + a + 3:,}', self.details['m.pdf', 'word limit'])

    def test_scratch_build_supplies_the_count(self):
        n, text = len(BODY.split()) + 1500, [wrap(BODY), wrap('word ' * 750), wrap('word ' * 750)]
        full = pdf([self.FRONT, *text, wrap('cell ' * 400), ['References', 'Smith.']])
        bare = pdf([self.FRONT, *text, ['Table ??', 'References', 'Smith.']])
        limits = {'max_words': n + 100, 'counts': ['text', 'notes', 'captions']}
        found = self.check([('m.pdf', full, {'role': 'manuscript', **limits}),
                            ('bare.pdf', bare, {'role': 'count', 'seen_by': 'nobody', **limits}),
                            ('title.txt', f'{TITLE}\nWord count: {n + 2:,}', {'role': 'title_page', 'seen_by': 'editors'})])
        self.assertEqual((found['m.pdf', 'word limit'], found['bare.pdf', 'word limit']), ('REVIEW', 'PASS'))
        self.assertEqual(found['package', 'stated word counts'], 'PASS')
        self.assertNotIn(('bare.pdf', 'unresolved references'), found)

    def test_second_set_of_properties_and_pictures(self):
        xmp = '<x:xmpmeta xmlns:x="adobe:ns:meta/"><creator>김리베라</creator></x:xmpmeta>'.encode()
        image = b'ET BI /W 1 /H 1 /CS /G /BPC 8 ID x EI BT /F1 9 Tf 40 700 Td 11 TL'
        found = self.one(pdf([self.FRONT, [*wrap(BODY), image], wrap(BODY), [*wrap(BODY), image]], xmp=xmp), identity=['김리베라'])
        self.assertEqual(found['identity in the XMP metadata'], 'FAIL')
        self.assertIn('p. 2, 4;', self.details['m.pdf', 'pictures'])

    def test_every_page_with_a_name_is_listed(self):
        named = [*wrap(BODY), 'Rivera agrees.']
        self.one(pdf([self.FRONT, named, named, wrap(BODY), named]), code=1)
        self.assertIn('3×: p. 2–3, 5 ', self.details['m.pdf', 'identity in the text'])

    def test_printed_line_numbers_are_not_words(self):
        n, numbered = len(BODY.split()), [x for i, l in enumerate(wrap(BODY), 1) for x in (str(i), l)]
        self.one(pdf([self.FRONT, numbered]), {'max_words': 9999})
        self.assertIn(f'at most {n + 2:,}', self.details['m.pdf', 'word limit'])

    def test_traces_in_properties_streams_and_split_strings(self):
        note = b'<</Subtype/Highlight/T(A. Rivera)>> /URI (https://osf.io/abcde/) /PTEX.FileName (/Users/arivera/fig.pdf) /D(cite.rivera2021rules) /D(cite.smith2020book)'
        pages = [self.FRONT, [*wrap(BODY), 'Write to a.rivera@', 'example.edu or see Table ?? below.']]
        found = self.one(pdf(pages, '/Author(Ana Rivera)', note), name='rivera_m.pdf', code=1, identity=[*IDENTITY, '김리베라'])
        for check in ('identity in the document properties', 'identity in the file name', 'identity in the text',
                      'annotations', 'unresolved references'):
            self.assertEqual(found[check], 'FAIL', check)
        self.assertNotIn('smith', self.details['rivera_m.pdf', 'citation keys'])
        for check in ('user folder in the file', 'citation keys', 'registry and repository links', 'fonts', 'author property'):
            self.assertEqual(found[check], 'REVIEW', check)

    def test_author_property_the_journal_asks_for(self):
        for info, status in (('/Author(Anonymous)', 'PASS'), ('', 'FAIL')):
            found = self.one(pdf([self.FRONT, wrap(BODY)], info), author_property='anonymous')
            self.assertEqual(found['author property'], status)

    def test_pages_without_text_are_not_passed(self):
        self.assertEqual(self.one(pdf([[], []]), code=1)['text'], 'NOT CHECKED')

    def test_missing_poppler_is_not_a_pass(self):
        found = self.one(pdf([self.FRONT, wrap(BODY)]), code=1, env={'PATH': ''})
        self.assertEqual(found['file'], 'NOT CHECKED')


if __name__ == '__main__':
    unittest.main()
