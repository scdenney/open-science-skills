<p align="center">
  <img src="https://img.shields.io/badge/OpenAI_Codex-45_open--science_skills-111111?style=for-the-badge&logo=openai&logoColor=white" alt="OpenAI Codex — 45 open-science skills">
</p>

# Codex skills

This directory contains 45 Open Science Skills in the open Agent Skills format. Codex reads them, and so does Google Antigravity, which takes its own version of three skills from [`../antigravity/`](../antigravity/README.md). Skill bodies name other skills by plain name (`citation-check`); type `$citation-check` in Codex or `/citation-check` in Antigravity to invoke one. They mirror the Claude Code library with two intentional differences:

- `presubmit` is omitted.
- [`orchestrate`](orchestrate/SKILL.md) is the Codex-native version of the plugin's lead-detecting `orchestrate`. It runs from an active `gpt-6.2-astra` or `gpt-6.2-sol` session at the selected effort. Astra keeps compact hard reasoning in the lead; Sol escalates unusually difficult units to Astra. Both modes route bounded work to Sol at medium effort and reserve Luna for tightly specified mechanical work. It was named `46-orchestrate` before v2.25.0.

The Claude Code aliases for retired names (`diverge-codex`, `paper-review-lite-codex`, `survey-flow-audit`, `fair-check`, the three OCR names) have no Codex counterpart; use the merged skill and name the mode (`$diverge --codex`, `$qualtrics-ops audit`, `$vlm-ocr clean`, and so on).

Every skill is a self-contained directory with `SKILL.md`, `agents/openai.yaml`, and only the references, scripts, or assets it needs. Codex supports these skills in the CLI, IDE extension, and app.

## Install

From the repository root, preview and install user-wide symlinks:

```bash
python3 plugin/scripts/install-codex.py --all --dry-run
python3 plugin/scripts/install-codex.py --all
```

The installer creates missing links, accepts correct existing links, and reports conflicting files, directories, or links without replacing them. A conflict returns a nonzero exit code; inspect it before making any change. Links follow this checkout's edits, including uncommitted changes.

For selected skills or a single repository:

```bash
python3 plugin/scripts/install-codex.py --skill orchestrate model-committee advisor
python3 plugin/scripts/install-codex.py --skill orchestrate --target /absolute/path/to/repo/.agents/skills
```

Invoke a skill as `$citation-check`, `$survey-design`, or another `$skill-name`. Codex can also load most skills implicitly from the task description. Restart Codex only if a new or changed skill does not appear automatically.

`$orchestrate` delegates work; `$model-committee` deliberates toward a decision. Explicit-only means a skill requires a direct invocation, not that it should be absent from the picker. If an installed skill is missing, refresh discovery, then restart Codex if needed. Use the exact `$skill-name`; do not enable implicit invocation to work around a stale picker.

See the official [Codex skills documentation](https://developers.openai.com/codex/skills) for discovery scopes and invocation behavior.

## Catalog

Every skill is model-invocable. Invoke one directly as `$skill-name`, or ask for what it does and let Codex match it. Each `agents/openai.yaml` carries `allow_implicit_invocation: true`, and `plugin/scripts/check.sh` fails if any skill is missing it.

| Area | Skills |
|---|---|
| Project setup | [`research-repo`](research-repo/SKILL.md) |
| Repo hygiene | [`sitrep`](sitrep/SKILL.md), [`finished`](finished/SKILL.md) |
| Orchestration | [`orchestrate`](orchestrate/SKILL.md), [`advisor`](advisor/SKILL.md) |
| Deliverable pipeline | [`deliverable-open`](deliverable-open/SKILL.md), [`deliverable-intake`](deliverable-intake/SKILL.md), [`deliverable-lint`](deliverable-lint/SKILL.md) |
| Ideation | [`diverge`](diverge/SKILL.md), [`research-grill`](research-grill/SKILL.md) |
| Research design | [`conjoint-cleaning`](conjoint-cleaning/SKILL.md), [`conjoint-design`](conjoint-design/SKILL.md), [`conjoint-diagnostics`](conjoint-diagnostics/SKILL.md), [`cross-national-design`](cross-national-design/SKILL.md), [`list-experiment`](list-experiment/SKILL.md), [`qualtrics-ops`](qualtrics-ops/SKILL.md), [`research-wayfinder`](research-wayfinder/SKILL.md), [`survey-data-audit`](survey-data-audit/SKILL.md), [`survey-design`](survey-design/SKILL.md) |
| Analysis | [`llm-calibration-logprobs`](llm-calibration-logprobs/SKILL.md), [`model-committee`](model-committee/SKILL.md), [`text-classification`](text-classification/SKILL.md), [`topic-modeling`](topic-modeling/SKILL.md) |
| Corpus processing | [`doc-to-markdown`](doc-to-markdown/SKILL.md), [`vlm-ocr`](vlm-ocr/SKILL.md), [`vlm-ocr-alice`](vlm-ocr-alice/SKILL.md) |
| Writing and reporting | [`hypothesis-building`](hypothesis-building/SKILL.md), [`literature-review`](literature-review/SKILL.md), [`methods-reporting`](methods-reporting/SKILL.md), [`narrative-building`](narrative-building/SKILL.md), [`paper-tex`](paper-tex/SKILL.md), [`beamer`](beamer/SKILL.md), [`pre-registration-writing`](pre-registration-writing/SKILL.md), [`data-management-plan`](data-management-plan/SKILL.md) |
| Figures and tables | [`figure-table-audit`](figure-table-audit/SKILL.md), [`figures`](figures/SKILL.md), [`tables`](tables/SKILL.md) |
| Manuscript QA | [`citation-check`](citation-check/SKILL.md), [`fact-check`](fact-check/SKILL.md), [`replication-package`](replication-package/SKILL.md), [`results-trace`](results-trace/SKILL.md), [`llm-use-disclosure`](llm-use-disclosure/SKILL.md) |
| Review and submission | [`journal-review`](journal-review/SKILL.md), [`paper-review-lite`](paper-review-lite/SKILL.md), [`referee-response`](referee-response/SKILL.md) |

## Variant notes

**`$model-committee` and its chairs.** The default members are Claude Opus/high, Gemini 4 Carbon (`gemini-4-carbon-high`), and Astra/xhigh, chaired by Fable/high; `members: claude,gemini` seats two. Use `chair: carbon` for a Carbon chair with Gemini 4 Neon as the Gemini member. Use `chair: astra` for an Astra/xhigh chair with GPT-6.2 Sol/xhigh as the GPT member; `chair: opus` for the explicit Opus chair; or `chair: sol` for a GPT-6.2 Sol chair with a GPT-6.1 Sol member. Claude’s `-carbon`, `-astra`, `-opus`, and `-sol` command aliases map to these parameters in Codex. Chairs aggregate under the predeclared rule without adding a vote; different tiers do not establish independence.

Member drivers need authentication and the network/process access permitted by the parent. Restricted sandboxes have blocked earlier nested calls; headless execution or approval `never` alone does not prohibit them. Report real errors and never fabricate a member response.

**`$diverge --codex`** uses a fresh Codex subagent context. It does not claim a second model family.

**`$paper-review-lite --codex`** keeps cross-model review by using Codex as lead and Claude Code's `claude -p` interface as the independent peer. It discloses and confirms external-credit use before running. Under sandbox, a `claude -p` call was observed to hang rather than complete, because network access is restricted. Read the `SKILL.md` before assuming a stalled call will resolve on its own. Ask for Gemini as well and it seats a third cohort through `scripts/agy-peer.sh`, with a ring cross-check.

**`$orchestrate`** is explicit-invocation only. It detects and verifies an active Astra or Sol session from current-thread metadata. Astra-lead mode keeps compact hard reasoning in the lead and uses Sol/high for demanding separable work. Sol-lead mode keeps orchestration and integration in the lead and escalates unusually difficult units to Astra/high or xhigh. Both use Sol/medium for bounded work and Luna/high for mechanical tasks. Prefer native model overrides with self-contained briefs and `fork_turns="none"`; use permitted CLI workers when native routing is unavailable. Keep trivial work local and inspect worker evidence. Claude is the default cross-vendor peer (`scripts/claude-peer.sh`); `scripts/agy-peer.sh` adds Gemini 4 Carbon as a third vendor on an irreversible call.

**`$advisor`** runs Astra for a separate, read-only review of one decision, at an effort the caller picks: `high` by default, `xhigh` for design decisions or stuck work, `max` rarely. The legacy `sol-advisor.sh` path remains compatible. The driver refuses existing output paths and publishes a final response only after a successful call.
