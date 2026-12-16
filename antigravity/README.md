# Antigravity skills

Google Antigravity reads skills in the open Agent Skills format, the same format the [`codex/`](../codex/README.md) tree uses. All 41 skills in `codex/` run in Antigravity. This directory holds a full replacement only for the skills whose instructions depend on the runtime:

| Skill | Why it differs |
|---|---|
| [`orchestrate`](orchestrate/SKILL.md) | Leads from the Antigravity session, routes work to subagents and `/run-workflow` scripts, and reaches Claude and Codex as cross-vendor peers. |
| [`advisor`](advisor/SKILL.md) | Escalates one decision to Gemini 4 Carbon through `agy -p`, where the Codex version calls GPT-6.3 Astra. |
| [`paper-review-lite`](paper-review-lite/SKILL.md) | The session supplies the Gemini cohort. `--claude` adds a Claude cohort and `--codex` adds a GPT cohort as the third. |

## Install

From the repository root:

```bash
python3 plugin/scripts/install-antigravity.py --all --dry-run
python3 plugin/scripts/install-antigravity.py --all
```

The installer links each skill into `~/.gemini/config/skills`, taking the version in this directory where one exists and the shared version in `codex/` otherwise. It creates missing links, accepts correct existing links, and reports conflicts without replacing anything. It removes a link only when it points to a skill that this checkout no longer has, so run it again after an update. Links follow this checkout's edits.

Antigravity also discovers `~/.agents/skills`, where the Codex installer puts its links, and gives `~/.gemini/config/skills` precedence on a name collision. If the Codex links are installed, `--overrides-only` links just the three skills above. For one repository, pass `--target /absolute/path/to/repo/.agents/skills`.

Run `/skills reload` in an open session, then invoke a skill as `/citation-check` or ask for what it does. In headless runs, `agy -p "/citation-check ..."` expands the skill unless `--disable-slash-commands` is set. A headless run cannot prompt for permission, so a shell command the skill needs is denied and the run ends with an empty response. Allow the commands for that run, for example `--settings '{"permissions":{"allow":["command(curl)","command(python3)"]}}'`.

## What a skill can assume here

- Subagents start with `invoke_subagent`; many independent units go in a `/run-workflow` script. Both take a model tier (`inherit`, `flash_lite`, `flash`, `pro`), not a model name or an effort.
- A skill cannot read the session's model from a shell. Skills report it as selected by the user and mark it unverified.
- A pinned model runs through [`agy-peer.sh`](orchestrate/scripts/agy-peer.sh): `agy -p` in plan mode with an explicit slug such as `gemini-4-carbon-high`. Plan mode is what blocks file edits in a headless run. An unknown slug fails.
- `AGENTS.md` and `GEMINI.md` are read as project rules, so the conventions the skills write to `AGENTS.md` apply without change.

Verified against `agy` 1.5.18 on 2026-11-27. The model names, the failure on an unknown slug, and the read-only behavior of plan mode were tested again on 1.5.31 on 2026-12-15. Model routing is in [`MODEL-POLICY.md`](../MODEL-POLICY.md).
