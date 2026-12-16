## Deliverable pipeline

This repository uses the deliverable pipeline. A deliverable, such as a talk, paper, course module, chapter, or referee report, is a folder with a `deliverable.yml` manifest and an append-only `HANDOFF.md`. Its research project has one shared `planning/` wiki. The skills named below come from the open-science-skills library. Claude Code calls one as `/oss:<name>`, Codex as `$<name>`, and Antigravity as `/<name>`.

At session start, find the nearest `deliverable.yml` from the task's path, or else the working directory, stopping at the repository root. Read the manifest, the newest `HANDOFF.md` entry, and the planning index (`00-README.md` in the manifest's `planning_dir`). List the captures in `inbox/` that do not end in `.done.md`. If the manifest sets `commons_root`, read the newest twenty lines of its `INDEX.md` that match `commons_tags`.

When the user dictates or types a braindump, write it verbatim to `inbox/YYYY-MM-DD-<slug>.md`, then invoke `deliverable-intake`. When the user requests a review of the whole deliverable, or before a release, invoke `deliverable-lint`. When the user opens a new deliverable, invoke `deliverable-open`. Before a release, run `check_deliverable.py ship --root <dir>` from the toolchain that those skills locate. For a course module, ask first whether to lint, because lint is not required.

At session end, invoke `finished`, which adds a dated entry to `HANDOFF.md`. If the manifest sets `commons_root`, ask once whether anything belongs in the research commons. Never revise another session's `HANDOFF.md` entry. Never edit a file in `inbox/`. Never store session state in `~/.claude/projects/*/memory/`.
