#!/usr/bin/env python3
"""Deterministic checks for a replication package.

Two tiers, deliberately separated.

  Static (default, always safe): reads files only. Seed, session-info, and
  lockfile presence; absolute paths that will not resolve on another machine;
  credential-shaped strings; a sha256 manifest of the data directory.

  Execution (--run, never the default): copies the package to a temporary
  directory and executes its master script there, then compares what appeared
  against the figure/table crosswalk.

The execution tier runs code the package's author wrote, which is arbitrary
code execution on this machine. It is off unless asked for, and the calling
skill must obtain the user's explicit authorization first.

Emits JSON on stdout (--json) or a short human summary, and exits non-zero if
any check fails, so it can gate a pipeline. A check that could not be made is
reported as not_checked, never as a pass.
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from pathlib import Path

MASTERS = [f"{stem}{ext}" for ext in (".R", ".r", ".py", ".sh", ".do")
           for stem in ("master", "run_all", "run_replication")] + ["Makefile"]
CODE_SUFFIXES = {".R", ".r", ".py", ".Rmd", ".qmd", ".do", ".ipynb", ".sh"}
DATA_DIRS = {"data", "input", "inputs"}
CROSSWALKS = ("docs/crosswalk.md", "analyze/docs/crosswalk.md", "crosswalk.md", "docs/figure-table-crosswalk.md")
LOCKFILES = ["renv.lock", "requirements.txt", "environment.yml", "Pipfile.lock", "uv.lock", "DESCRIPTION"]
SEED_PAT = re.compile(r"set\.seed\s*\(|np\.random\.seed\s*\(|random\.seed\s*\(|default_rng\s*\(|set\s+seed\s", re.I)
SESSION_PAT = re.compile(r"sessionInfo\s*\(|session_info\s*\(|sessioninfo::|pip\s+freeze|platform\.platform\s*\(", re.I)
ABS_PAT = re.compile(r"""["'](/(?:Users|home|mnt|media)/[^"']+|[A-Z]:\\\\[^"']+)["']""")
CRED_PAT = re.compile(
    r"(?:api[_-]?key|secret|passwd|password|token|bearer)\s*[=:]\s*[\"'][^\"']{8,}[\"']"
    r"|sk-[A-Za-z0-9]{20,}|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}", re.I)
OUTPUT_PAT = re.compile(r"[\w./-]+\.(?:pdf|png|svg|eps|jpe?g|tiff?|tex|csv|xlsx|docx|rds|html)\b", re.I)
# Crosswalk rows for items no script writes, as in the template's "hand-drawn; not generated".
BY_HAND_PAT = re.compile(r"not generated|not re-?run|hand-?(?:drawn|made|formatted)|typed in|drawn in", re.I)
# These words mean "made by hand" only in a row that names no script.
MAYBE_HAND_PAT = re.compile(r"conceptual|typeset", re.I)
SCRIPT_PAT = re.compile(r"[\w./-]+\.(?:R|py|Rmd|qmd|do|ipynb|sh)\b", re.I)
# Crosswalk columns that hold the exhibit's own words, which say nothing about how it was made.
CAPTION_COL_PAT = re.compile(r"caption|label|title", re.I)
# Crosswalk columns that name code, sources, or captions instead of an output file.
OTHER_COL_PAT = re.compile(r"script|\bby\b|referenced|source|caption|label|title|\bwhy\b", re.I)
RULE_PAT = re.compile(r"[\s|:]*-[\s|:-]*")  # the |---|---| line under a table header


def add(findings, ok, check, detail, severity="fail"):
    findings.append({"check": check, "status": "pass" if ok else severity, "detail": detail})
    return ok


def not_checked(findings, check, detail):
    findings.append({"check": check, "status": "not_checked", "detail": detail})


def code_files(root):
    skip = {".git", "renv", "node_modules", "__pycache__", ".venv"}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.suffix in CODE_SUFFIXES and not (skip & set(p.parts)):
            yield p


def static_checks(root, findings):
    code = list(code_files(root))
    add(findings, bool(code), "code-present", f"{len(code)} analysis files found" if code
        else "no analysis code found under the package root")

    master = next((m for m in MASTERS if (root / m).exists()), None)
    add(findings, master is not None,
        "master-script", f"master script is {master}" if master
        else f"no master script; looked for {', '.join(MASTERS)}")

    blob = ""
    for p in code:
        try:
            blob += p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            pass

    add(findings, bool(SEED_PAT.search(blob)), "seed",
        "a random seed is set" if SEED_PAT.search(blob)
        else "no seed found; stochastic results will not reproduce exactly")
    add(findings, bool(SESSION_PAT.search(blob)), "session-info",
        "session or environment info is recorded" if SESSION_PAT.search(blob)
        else "nothing records the session or environment", severity="warn")

    locks = [l for l in LOCKFILES if (root / l).exists()]
    add(findings, bool(locks), "lockfile",
        f"dependency manifest present: {', '.join(locks)}" if locks
        else f"no dependency manifest; looked for {', '.join(LOCKFILES)}")

    abs_hits = []
    for p in code:
        try:
            for m in ABS_PAT.finditer(p.read_text(encoding="utf-8", errors="replace")):
                abs_hits.append(f"{p.relative_to(root)}: {m.group(1)[:60]}")
        except OSError:
            pass
    add(findings, not abs_hits, "relative-paths",
        "no machine-specific absolute paths" if not abs_hits
        else f"{len(abs_hits)} absolute path(s), first: {abs_hits[0]}")

    cred_hits = []
    for p in code:
        try:
            if CRED_PAT.search(p.read_text(encoding="utf-8", errors="replace")):
                cred_hits.append(str(p.relative_to(root)))
        except OSError:
            pass
    add(findings, not cred_hits, "no-credentials",
        "no credential-shaped strings" if not cred_hits
        else f"possible credential in: {', '.join(cred_hits[:3])}")
    return master


def data_manifest(root):
    """Hash every file in the data folders of either layout (compact or build/analyze)."""
    manifest = {}
    dirs = [d for base in (root, root / "build", root / "analyze") if base.is_dir()
            for d in sorted(base.iterdir()) if d.is_dir() and d.name.lower() in DATA_DIRS]
    for d in dirs:
        for p in sorted(d.rglob("*")):
            if p.is_file():
                h = hashlib.sha256()
                with p.open("rb") as f:
                    for chunk in iter(lambda: f.read(1 << 20), b""):
                        h.update(chunk)
                manifest[str(p.relative_to(root))] = {"sha256": h.hexdigest(), "bytes": p.stat().st_size}
    return manifest


def crosswalk_rows(text):
    """(row without its caption, the part that can name an output): table cells by column, or whole lines without a table."""
    lines = text.splitlines()
    if not any(line.lstrip().startswith("|") for line in lines):
        return [(line, line) for line in lines]
    rows, other, captions = [], set(), set()
    for line, following in zip(lines, lines[1:] + [""]):
        if not line.lstrip().startswith("|") or RULE_PAT.fullmatch(line):
            continue
        cells = line.strip().strip("|").split("|")
        if RULE_PAT.fullmatch(following):  # this row is the header
            other = {i for i, c in enumerate(cells) if OTHER_COL_PAT.search(c)}
            captions = {i for i, c in enumerate(cells) if CAPTION_COL_PAT.search(c)}
            continue
        rows.append(("|" + "|".join(c for i, c in enumerate(cells) if i not in captions),
                     " ".join(c for i, c in enumerate(cells) if i not in other)))
    return rows


def crosswalk_targets(root):
    """Files the crosswalk says a script writes, files it marks as made by hand, rows naming no file, its path."""
    for name in CROSSWALKS:
        p = root / name
        if p.exists():
            made, by_hand, no_file = set(), set(), 0
            for row, claim in crosswalk_rows(p.read_text(encoding="utf-8", errors="replace")):
                files = OUTPUT_PAT.findall(claim)
                hand = BY_HAND_PAT.search(row) or (MAYBE_HAND_PAT.search(row) and not SCRIPT_PAT.search(row))
                (by_hand if hand else made).update(files)
                no_file += row.lstrip().startswith("|") and not files and not hand
            return sorted(made), sorted(by_hand - made), no_file, name
    return [], [], 0, None


def absent(claims, files):
    """Claims with no match in files. A claim matches on its whole path, so a bare name matches anywhere."""
    paths = ["/" + f for f in files]
    return [c for c in claims if not any(p.endswith("/" + c.removeprefix("./").lstrip("/")) for p in paths)]


def snapshot(folder):
    return {str(p.relative_to(folder)): (p.stat().st_mtime_ns, p.stat().st_size)
            for p in folder.rglob("*") if p.is_file()}


def execute(root, master, findings, timeout):
    if master is None:
        not_checked(findings, "clean-room-run", "no master script to run")
        return
    if master.endswith(".do"):
        not_checked(findings, "clean-room-run", "run Stata yourself: its batch mode exits 0 even when the script fails")
        return
    with tempfile.TemporaryDirectory(prefix="replication-verify-") as tmp:
        dest = Path(tmp) / root.name
        shutil.copytree(root, dest, ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv"))
        before = snapshot(dest)
        if master == "Makefile":
            cmd = ["make"]
        elif master.lower().endswith(".r"):
            cmd = ["Rscript", master]
        elif master.endswith(".sh"):
            cmd = ["bash", master]
        else:
            cmd = [sys.executable, master]
        if shutil.which(cmd[0]) is None:
            not_checked(findings, "clean-room-run", f"interpreter not installed: {cmd[0]}")
            return
        t0 = time.time()
        # Own process group, so a timeout also stops whatever the master script started.
        proc = subprocess.Popen(cmd, cwd=dest, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                errors="replace", env={**os.environ, "CI": "1"}, start_new_session=True)
        try:
            out, err = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            proc.communicate()
            add(findings, False, "clean-room-run", f"timed out after {timeout}s")
            return
        secs = round(time.time() - t0, 1)
        ok = proc.returncode == 0
        tail = (err or out or "").strip().splitlines()
        add(findings, ok, "clean-room-run",
            f"{' '.join(cmd)} exited {proc.returncode} in {secs}s"
            + ("" if ok else f"; last line: {tail[-1][:200] if tail else '(no output)'}"))

        # Packages usually ship their outputs, so count files the run rewrote as well as new ones.
        after = snapshot(dest)
        written = sorted(f for f, state in after.items() if before.get(f) != state)
        add(findings, bool(written), "outputs-produced",
            f"{len(written)} file(s) written or rewritten" if written else "the run wrote no files",
            severity="warn")

        made, by_hand, no_file, src = crosswalk_targets(root)
        if made or by_hand:
            missing = absent(made, written) + absent(by_hand, after)
            add(findings, not missing, "crosswalk",
                (f"{len(made)} output(s) in {src} were written by the run; {len(by_hand)} made by hand are present"
                 if not missing else f"{len(missing)} of {len(made) + len(by_hand)} file(s) in {src} "
                 f"not written by the run, or made by hand and absent: {', '.join(missing[:5])}")
                + (f"; {no_file} row(s) name no file" if no_file else ""))
        else:
            not_checked(findings, "crosswalk", f"{src} names no output files" if src else "no crosswalk found")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", required=True, type=Path, help="the replication package directory")
    ap.add_argument("--run", action="store_true",
                    help="also execute the master script in a temp copy (arbitrary code execution)")
    ap.add_argument("--timeout", type=int, default=1800, help="seconds before the run is abandoned")
    ap.add_argument("--json", action="store_true", help="emit findings.json to stdout")
    a = ap.parse_args()

    root = a.root.expanduser().resolve()
    if not root.is_dir():
        sys.exit(f"not a directory: {root}")

    findings = []
    master = static_checks(root, findings)
    manifest = data_manifest(root)
    if manifest:
        add(findings, True, "data-manifest", f"{len(manifest)} data file(s) hashed")
    else:
        not_checked(findings, "data-manifest", "no files in a data directory")
    if a.run:
        execute(root, master, findings, a.timeout)
    else:
        not_checked(findings, "clean-room-run", "not run; pass --run to execute")

    failed = [f for f in findings if f["status"] == "fail"]
    skipped = [f["check"] for f in findings if f["status"] == "not_checked"]
    report = {"root": str(root), "executed": a.run, "verdict": "fail" if failed else "pass", "not_checked": skipped,
              "findings": findings, "data_manifest": manifest}
    if a.json:
        print(json.dumps(report, indent=2))
    else:
        for f in findings:
            print(f"  {f['status'].upper().replace('_', ' '):11} {f['check']:18} {f['detail']}")
        print(f"\nverdict: {report['verdict']} ({len(failed)} failed, {len(skipped)} not checked)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
