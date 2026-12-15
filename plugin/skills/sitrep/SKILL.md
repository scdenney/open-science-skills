---
name: sitrep
description: Start-of-session situational report for a research or code repository. Reads the handoff, log, or status files the project actually keeps, checks live git state, and reports the objective, verified baseline, open tasks, blockers, and next actions, flagging where the documents and the repository disagree. Use when resuming work after time away or before changing anything. Its end-of-session twin is finished.
argument-hint: '[optional: a subsystem or question to focus the report on]'
---

# Situational report

Answer one question: **where does this project actually stand right now?** The value is in the gap between what the project's own documents claim and what the repository shows. Report the gap; never launder a stale document into a current fact.

## 0. Defer to the repository first

`Glob` for `*sitrep*` and `*status*` as `.claude/skills/<pattern>/SKILL.md` and `.claude/commands/<pattern>.md` — the patterns catch variants such as `project-sitrep.md`. If one matches, `Read` it, follow its instructions instead of the steps below, and say which file you used. If several match, pick the closest name and say which. Otherwise continue here.

## 1. Learn the project's conventions

Read `CLAUDE.md` and `AGENTS.md` if present; they usually state the handoff or logging convention. Fall back to `README.md` for orientation. Then find the project's own memory: `HANDOFF.md`, `CODEX_HANDOFF.md`, `STATUS.md`, `SESSION_LOG.md`, `NOTES.md`, or a `logs/` directory with dated entries.

Use what the project has. If it keeps none, say so rather than inventing a format. These files can run to thousands of lines, so read the header and the newest entries first, and go further back only for an item that a newer entry still depends on.

## 2. Check live state

```
GIT_TERMINAL_PROMPT=0 git fetch --quiet
git status -sb | head -1
git status --short
git log --oneline -n 8
git log --oneline -n 8 ..@{upstream}
```

Two failure modes are worth the extra commands. **A detached or behind branch:** fetch first. Without it, git compares the branch with the upstream it last saw, so a clone that is many commits behind looks current. Fetching changes no files. If the fetch or the last command fails (offline, no credentials, no upstream), say that the upstream position was not checked. **Working-tree drift:** if the project syncs files outside git (Syncthing, Dropbox, a shared mount), a large uncommitted diff may be someone else's committed work that this clone's `.git` has not seen. Check before treating it as local change.

## 3. Confirm load-bearing artifacts, only if the project names them

If `CLAUDE.md` or `README.md` names specific data files, build outputs, or directories as load-bearing, spot-check that they exist.

## 4. Report

Order by priority, not by discovery order. Cite concrete paths and commands.

- **Current objective** — from the handoff document if one exists, otherwise inferred from recent commits and `README.md`. Say which.
- **Completed baseline** — what is done *and verified*. Distinguish "committed" from "verified"; they are not the same claim.
- **Open tasks** — what is queued, with the file or command each would start from.
- **Risks and blockers** — anything stale, missing, half-finished, or contradicted by what the repository shows. When a handoff names commits, branches, artifacts, or versions the repository no longer matches, say so and propose the exact fix.
- **Immediate next actions** — a short numbered list the user can approve in one line.
