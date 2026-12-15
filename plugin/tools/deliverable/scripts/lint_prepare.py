#!/usr/bin/env python3
"""lint_prepare.py -- reserve a lint run and write everything the workers need.

    lint_prepare.py --root DIR [--budget USD] [--mode manual|headless] [--sections a,b]
                    [--skip-fast] [--no-build] [--check PATH]

Creates checks/YYYY-MM-DD[-N]/ (never reuses a directory), runs the fast gate
into <run>/fast.json (absolute path; --skip-fast writes {"skipped": true}),
freezes the input hash and start time in <run>/inputs/run.json, writes
<run>/inputs/index.json (every manifest section, with absolute worker output
paths, including sections omitted by --sections, marked so), and one
<run>/inputs/section-<id>.md per selected section (manifest fields, argument
map, gate citation status for its lines, voice summary, neighbours, the
line-numbered section text, speaker notes for decks, knowledge-base source
paths when the manifest names one). Prints the run directory. Both vendors
call this before launching finders; lint_adjudicate.py consumes the result.
"""
import argparse, datetime as dt, json, os, re, subprocess, sys
from pathlib import Path
import yaml
from check_deliverable import CITE_LATEX, CITE_PANDOC_KEY

VOICE_CANDIDATES = [Path.home() / ".claude/skills/sci-edit/voice.md",
                    Path.home() / "Documents/GitHub/resources/writing-toolkit/voice.md",
                    Path.home() / "Documents/github/resources/writing-toolkit/voice.md",
                    Path.home() / ".agents/skills/sci-edit/voice.md",
                    Path.home() / ".gemini/config/skills/sci-edit/voice.md"]

def voice_summary():
    for p in VOICE_CANDIDATES:
        try: text = p.read_text(encoding="utf-8", errors="replace")
        except OSError: continue  # absent, or a sandbox denies the path
        rules = re.findall(r"^### (R\d+\. [^\n]+)", text, re.M)
        if rules:
            return "Voice rules (%s; slide text is fragmentary by design, judge sentences and notes):\n" % p + "\n".join("- " + r for r in rules)
    return None

def cited_keys(text):
    text = re.sub(r"(?m)^@\S+\s*$", "", text)  # field names in a content-keys file
    keys = {k.strip() for group in CITE_LATEX.findall(text) for k in group.split(",")}
    keys.update(re.findall(r"(?<![\w@.])" + CITE_PANDOC_KEY.pattern, text))  # [@key] and bare @key, not an address
    return sorted(keys - {"", "*"})

def reserve(root):
    today = dt.date.today().isoformat(); base = root / "checks"; base.mkdir(exist_ok=True)
    n = 0
    while True:
        cand = base / (today if n == 0 else "%s-%d" % (today, n + 1))
        try:
            cand.mkdir(); return cand
        except FileExistsError:
            n += 1

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True); ap.add_argument("--budget", type=float, default=3.0); ap.add_argument("--mode", default="manual")
    ap.add_argument("--sections"); ap.add_argument("--skip-fast", action="store_true"); ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--check", default=str(Path(__file__).with_name("check_deliverable.py")))
    a = ap.parse_args()
    root = Path(a.root).resolve(); m = yaml.safe_load((root / "deliverable.yml").read_text(encoding="utf-8")) or {}
    py = sys.executable
    def gate(command):  # a crash must not pass for an empty answer
        r = subprocess.run([py, a.check, command, "--root", str(root)], capture_output=True, text=True)
        if r.returncode: sys.exit("lint_prepare: check_deliverable.py %s failed\n%s" % (command, r.stderr.strip()))
        return r.stdout.strip()
    h, sections = gate("hash"), json.loads(gate("sections"))
    if not sections: sys.exit("lint_prepare: the manifest yields no sections; check sections_from and sections_files")
    run = reserve(root); (run / "inputs").mkdir(); (run / "finders").mkdir()
    started = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    # fast gate
    fast_path = run / "fast.json"
    build = not a.no_build and a.mode != "headless"
    if a.skip_fast:
        fast_path.write_text(json.dumps({"skipped": True, "items": [], "summary": {}}, indent=2) + "\n", encoding="utf-8"); fast_state = "skipped"
    else:
        cmd = [py, a.check, "--root", str(root), "--json", str(fast_path)] + (["--build"] if build else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        fast_state = "failed" if r.returncode else "passed"
    want = set(s.strip() for s in a.sections.split(",")) if a.sections else None
    kb = m.get("knowledge_base"); kbdir = (root / kb).resolve() if kb else None
    index = []
    for s in sections:
        sid, f = str(s.get("id")), s.get("file")
        why = "the manifest names no file" if not f else "file not found: %s" % f if not (root / f).is_file() else \
              "omitted by --sections" if want is not None and sid not in want else None
        sel = why is None
        index.append({"id": sid, "title": s.get("title"), "file": f, "line": s.get("line"), "end_line": s.get("end_line"),
                      "selected": sel, "reason": why, "input": str(run / "inputs" / ("section-%s.md" % sid)) if sel else None,
                      "out": str(run / "finders" / ("section-%s.json" % sid))})
    (run / "inputs" / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (run / "inputs" / "run.json").write_text(json.dumps({"schema": 1, "id": m.get("id"), "root": str(root), "run": str(run), "started": started,
        "input_hash": h, "mode": a.mode, "budget_usd": a.budget, "fast_gate": fast_state, "build_checked": build and not a.skip_fast,
        "knowledge_base": str(kbdir) if kbdir else None, "required_dimensions": ["clarity", "claim_source", "consistency"] + (["support"] if kbdir else []),
        "global_out": str(run / "finders" / "global.json")}, indent=2) + "\n", encoding="utf-8")
    # per-section inputs
    fast = json.loads(fast_path.read_text(encoding="utf-8")); cites = [i for i in fast.get("items", []) if i.get("check") == "citations"]
    pd = root / (m.get("planning_dir") or "planning"); amap = ""
    for name in ("00-README.md", "01-brief.md"):
        p = pd / name
        if p.exists(): amap += p.read_text(encoding="utf-8", errors="replace") + "\n\n"
    voice = voice_summary() or "(voice rules not found on this machine; clarity question limited to plain readability)"
    files = {}
    def lines_of(f):
        if f not in files: files[f] = (root / f).read_text(encoding="utf-8", errors="replace").splitlines() if f and (root / f).is_file() else []
        return files[f]
    def opening(i):  # an explicit section names a file but no line
        if not 0 <= i < len(index): return "(none)"
        n = int(index[i]["line"] or 1)
        return "\n".join(lines_of(index[i]["file"])[n-1:n+2])
    notes = (root / "notes.md").read_text(encoding="utf-8", errors="replace") if (root / "notes.md").exists() else ""
    fields = "audience: %s\nclaim: %s\ndone: %s" % (str(m.get("audience", "")).strip(), str(m.get("claim", "")).strip(), str(m.get("done", "")).strip())
    kind = {"course": "module"}.get(m.get("kind"), m.get("kind", ""))  # a course uses the module profile
    kind_file = Path(__file__).resolve().parent.parent / "kinds" / ("%s.md" % kind)
    kind_q = ""
    if not kind_file.exists():
        print("no profile for kind %r; its lint questions were not added" % kind, file=sys.stderr)
    else:
        kt = kind_file.read_text(encoding="utf-8")
        mm = re.search(r"^## Lint questions\n(.*?)(?=^## |\Z)", kt, re.S | re.M)
        section_q = re.sub(r"^- Global:.*\n?", "", mm.group(1), flags=re.M).strip() if mm else ""  # the global pass answers those
        if section_q: kind_q = "\n## Kind-specific questions (%s)\n%s\n" % (m.get("kind"), section_q)
    for k, s in enumerate(index):
        if not s["selected"]: continue
        L = lines_of(s["file"]); lo, hi = int(s["line"] or 1), int(s["end_line"] or len(L))
        block = "\n".join("%5d  %s" % (n, L[n - 1]) for n in range(lo, min(hi, len(L)) + 1))
        prev, nxt = opening(k - 1), opening(k + 1)
        cs = [c for c in cites if (c.get("file") or "").endswith(s["file"].split("/")[-1]) and lo <= (c.get("line") or 0) <= hi]
        cstat = "\n".join("- line %s: %s: %s" % (c.get("line"), c.get("status"), c.get("msg")) for c in cs) or "- no citation problems reported by the gate in this section"
        cstat += "\n(A citation the gate resolved is not listed; treat unlisted citations as resolved.)"
        if not cites: cstat = "- the gate did not check citations in this run. Judge only whether each claim names a source; call no source resolved."
        nb = ""
        if notes:
            mm = re.search(r"^## %s\.\s.*?(?=^## |\Z)" % re.escape(s["id"].split("-")[-1]), notes, re.S | re.M)
            nb = "\n## Speaker notes for this section (notes.md)\n" + (mm.group(0).strip() if mm else "(none found)") + "\n"
        kbtxt = ""
        if kbdir and kbdir.is_dir():
            keys = cited_keys("\n".join(L[lo-1:hi]))
            hits = {key: sorted(kbdir.glob(key + "*.md")) for key in keys}
            found = ["- %s" % p for key in keys for p in hits[key]]
            found += ["- no file named after %s; look for its author and year in %s" % (key, kbdir) for key in keys if not hits[key]]
            if not keys: found = ["- no citation keys in this section. If it credits nothing to a source, set support coverage to true. If it cites by author and year, look for those sources in %s." % kbdir]
            elif not any(hits.values()): found.append("If no source turns up, support is NOT CHECKED for this section: set its coverage to false.")
            kbtxt = "\n## Knowledge-base sources for this section's citations\n" + "\n".join(found) + "\n"
        support_q = "\n4. Support: for each claim attributed to a cited source, does the source's Markdown say it? Quote the passage with its file. Unsupported = P1 (dimension support); contradicted = P0 with the passage as verification; source file missing = report once as `not in knowledge base` (P2).\n" if kbdir else ""
        text = f"""# Lint input: section {s['id']} — {s['title']}

Deliverable: {m.get('id')} ({m.get('kind')}): {m.get('title')}
{fields}

## Argument map (planning wiki)
{amap or '(no planning index found)'}
## Citation status from the deterministic gate (this section's lines)
{cstat}

## {voice}

## Previous section (first lines)
{prev}

## SECTION TEXT ({s['file']}, line-numbered; `@key` lines are field names, not prose)
{block}

## Next section (first lines)
{nxt}
{nb}{kbtxt}{kind_q}
## Questions to answer for the SECTION TEXT only
1. Clarity and voice: sentences a first reader would read twice; the tells in the voice rules; jargon used before it is defined here or earlier.
2. Claim-to-source: every factual or empirical claim: does it name a source, and is that source resolved (see the gate's status list)? Unsourced claim = P1. A claim whose named source the gate listed as unverified = P0 (quote the gate line as the verification).
3. Consistency: numbers that disagree with the notes or another section; a term used for two things, or two terms for one thing.{support_q}
## Output contract
Write ONE JSON object to {s['out']}:
{{"section": "{s['id']}", "coverage": {{"clarity": true, "claim_source": true, "consistency": true{', "support": true' if kbdir else ''}}}, "findings": [{{"severity": "P0|P1|P2", "dimension": "clarity|claim-source|consistency{'|support' if kbdir else ''}", "rule": "...", "file": "{s['file']}", "line": <int>, "quote": "<verbatim from the section, max 120 chars>", "finding": "...", "action": "...", "verification": "<gate line or source passage for a P0, else n/a>"}}]}}
Set a coverage value to false if you could not answer that question. Quotes verbatim from the section text only; never invent a source or a number; an empty findings list is valid.
"""
        Path(s["input"]).write_text(text, encoding="utf-8")
    print(run)

if __name__ == "__main__":
    main()
