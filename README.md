<p align="center">
  <img src="assets/hero.jpg" alt="Open Science Skills, vintage typewriter, globe, and books labeled Open Access, Collaboration, Transparency, Reproducibility, beneath a framed title sign." width="900">
</p>

# Open Science Skills

[![Claude Code](https://img.shields.io/badge/Claude_Code-plugin-D97757?logo=anthropic&logoColor=white)](https://code.claude.com/docs/en/skills)
[![OpenAI Codex](https://img.shields.io/badge/OpenAI_Codex-library-111111?logo=openai&logoColor=white)](codex/README.md)
[![Google Antigravity](https://img.shields.io/badge/Google_Antigravity-library-4285F4?logo=google&logoColor=white)](antigravity/README.md)
[![version](https://img.shields.io/badge/version-2.47.0-blue)](https://github.com/scdenney/open-science-skills/releases)
[![license](https://img.shields.io/badge/license-CC%20BY--NC%204.0-lightgrey)](LICENSE)
[![Claude skills](https://img.shields.io/badge/Claude_skills-44-D97757?logo=anthropic&logoColor=white)](#skills)
[![Codex skills](https://img.shields.io/badge/Codex_skills-44-111111?logo=openai&logoColor=white)](#skills)
[![Antigravity skills](https://img.shields.io/badge/Antigravity_skills-44-4285F4?logo=google&logoColor=white)](#skills)
[![updated](https://img.shields.io/badge/updated-December%202026-green)](https://github.com/scdenney/open-science-skills/commits/main)
[![sources](https://img.shields.io/badge/sources-150%2B-purple)](SOURCES.md)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen)](#contributing)

Open Science Skills is a library of 44 agentic skills for Claude Code, with a parallel 44-skill library for OpenAI Codex and Google Antigravity, written for computational social scientists and digital humanists. Each skill is meant to work the way the field expects. Identify the data-generating process before proposing an estimator, and design experiments and instruments to a standard. Drafts are held to established reporting norms.

The library follows the research lifecycle. It covers survey design, list experiments, topic modeling, LLM text classification, VLM-based OCR pipelines, manuscript QA, multi-model orchestration, and transparent reporting under APSA, JARS, DA-RT, TOP, and FAIR expectations. Every skill is grounded in published methods sources and based on best practices for writing skills. See [SOURCES.md](SOURCES.md) for the bibliography of 150+ works consulted.

This is the toolkit I use in my own research, and it grows as I add sources and skills. The authoring is mine, with editing help from Opus 5, Fable 5.1, and ChatGPT 5.5/6.

| Platform | Skills | Invoke |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/skills) | 44, as the [`oss` plugin](plugin/skills) | `/oss:skill-name` |  
| [OpenAI Codex](https://developers.openai.com/codex/skills) | 44, as the [`codex/` library](codex/README.md) | `$skill-name` |  
| [Google Antigravity](https://antigravity.google/docs/skills) | 44, the same library plus the [`antigravity/` overrides](antigravity/README.md) | `/skill-name` |  

The libraries differ only in invocation and tooling. The Codex `orchestrate` is the Codex-native version led by the active GPT-6.3 Astra or GPT-6.2 Sol session, with mode-aware routing between them. See [`codex/README.md`](codex/README.md). Antigravity reads the same skill folders as Codex. Three skills whose instructions depend on the runtime (`orchestrate`, `advisor`, `paper-review-lite`) have Antigravity versions in [`antigravity/`](antigravity/README.md).

Model selection and reusable migration practices are documented in [MODEL-POLICY.md](MODEL-POLICY.md).

[Quick start](#quick-start) · [Skills](#skills) · [Recommended](#recommended-companion-skills) · [How skills trigger](#how-skills-trigger) · [Installation](#installation) · [Sources](#knowledge-base-and-sources) · [Contributing](#contributing) · [License](#license)

---

## Quick start

Install the plugin from the marketplace, user-wide across all projects, or add `--scope project` for one project only:

```bash
# Step 1: Register the marketplace (one-time)
claude plugin marketplace add scdenney/open-science-skills

# Step 2: Install the plugin
claude plugin install oss@open-science-skills

# Project-only install
claude plugin install oss@open-science-skills --scope project
```

Then invoke a skill by name, for example `/oss:conjoint-design`, anywhere in a message, or ask for what it does in plain words. A session carries only the skill descriptions; a skill's body loads when it runs (see [Skills](#skills)).

On Codex and Antigravity there is no plugin. Install the skills library instead (see [Codex](#codex) and [Antigravity](#antigravity)).

---

## How skills trigger

Every skill is model-invocable. Name one, with `/oss:skill-name` in Claude Code, `$skill-name` in Codex, or `/skill-name` in Antigravity, at the start of a message, in the middle of one, or in an earlier turn, or ask for what it does in plain words, and the session reads it into context and runs it. Until then only its description is loaded. Codex CLI 0.176.0 and later load only the name unless you change [a setting](codex/README.md#install).

Claude Code caps the list of descriptions at 1 percent of the context window, about 30,000 characters on a model with a 1M-token window. This library uses about 26,000 of them. With other plugins installed the list overflows, and Claude Code then shows the skills you use least by name only. Naming such a skill still works, but a request in plain words may not reach it. To keep every description, add `"skillListingBudgetFraction": 0.02` to your user or project `settings.json`. `/skill-doctor` shows what each skill costs and how often you use it.

The orchestration and delegated-review skills (`orchestrate`, `advisor`, `model-committee` and its chair variants, `diverge --gemini` or `--codex`, and `paper-review-lite --gemini` or `--codex`) start subagents or an external model. Their descriptions tie them to an explicit request; name them rather than leaving a session to infer them, since each one spends tokens on other models.

---

## Installation

### Claude Code

The recommended install is the plugin, shown in [Quick start](#quick-start). It registers the marketplace and installs all 44 skills, each of which registers as its own `/oss:` slash command, plus four alias commands that start a skill in a preset mode. The command prefix is `oss:`, for open science skills. The marketplace and the repository are both named `open-science-skills`.

To try the plugin for one session without installing:

```bash
git clone https://github.com/scdenney/open-science-skills.git
cd open-science-skills && claude --plugin-dir ./plugin
```

<details>
<summary><b>Selective install</b> – pick specific skills, outside the `/oss:` namespace</summary>

Clone the repository and run the interactive installer, which lists the skills and installs your choices to `./.claude/skills/` (current project) by default:

```bash
git clone https://github.com/scdenney/open-science-skills.git
cd open-science-skills
bash plugin/scripts/install.sh
```

Other targets and non-interactive selection:

```bash
# Install to user-wide skills directory (all projects)
bash plugin/scripts/install.sh --target ~/.claude/skills

# Install specific skills non-interactively
bash plugin/scripts/install.sh --skill conjoint-design survey-design list-experiment

# Install all skills
bash plugin/scripts/install.sh --all --target ~/.claude/skills
```

Restart Claude Code after installing.

</details>

<details>
<summary><b>Manual copy</b> – a single skill by hand</summary>

Copy the whole skill folder, since many skills ship reference, asset, or script files their `SKILL.md` points at (replace `your-project` with your project's path):

```bash
git clone https://github.com/scdenney/open-science-skills.git

# Project-level (current project only) – copy the whole skill folder:
# many skills ship reference/, assets/, or scripts/ files their SKILL.md points at
mkdir -p your-project/.claude/skills
cp -R open-science-skills/plugin/skills/conjoint-design \
   your-project/.claude/skills/

# User-wide (all projects)
mkdir -p ~/.claude/skills
cp -R open-science-skills/plugin/skills/list-experiment ~/.claude/skills/
```

A copied skill is invoked by its own name. The `/oss:` namespace and the alias commands require the plugin.

</details>

### Codex

Codex discovers skills under `.agents/skills` (repository) and `~/.agents/skills` (user-wide). From this repository's root, preview and install all 44 Codex skills without replacing existing paths:

```bash
python3 plugin/scripts/install-codex.py --all --dry-run
python3 plugin/scripts/install-codex.py --all
```

Run it again after an update. It links new skills and removes the links to retired ones. For selective and repository-scoped install, plus the Codex catalog, see [`codex/README.md`](codex/README.md).

### Antigravity

Antigravity discovers skills under `.agents/skills` (repository), `~/.gemini/config/skills` (user-wide), and `~/.agents/skills` (shared with other tools), and the first two take precedence on a name collision. From this repository's root, preview and install all 44 skills without replacing existing paths:

```bash
python3 plugin/scripts/install-antigravity.py --all --dry-run
python3 plugin/scripts/install-antigravity.py --all
```

The installer links the Antigravity version of a skill where one exists and the shared version otherwise. If the Codex links are already in `~/.agents/skills`, `--overrides-only` adds just the Antigravity versions. Run it again after an update, as for Codex, and then `/skills reload` in an open session. See [`antigravity/README.md`](antigravity/README.md).

---

## Skills

Every skill in the library is model-invocable. A session loads the skill descriptions, about 6,000 tokens for the full library if they fit the [list budget](#how-skills-trigger), and reads a skill’s body only when it runs. Invoke one by name (`/oss:conjoint-design`) anywhere in a message, or ask for what it does in plain words.

Versions before 2.39.0 hid most skills behind `disable-model-invocation: true` to keep that baseline near zero. The flag does more than hide a description: Claude Code rejects the Skill-tool call itself unless `/name` was typed as a standalone token in the current turn, so a skill named mid-message, in an earlier turn, by dictation, or from inside another skill failed with an error and had to be retyped. The descriptions cost less than the failed invocations did. No skill carries the flag now, every Codex twin sets `allow_implicit_invocation: true` (see [`codex/README.md`](codex/README.md)), and `plugin/scripts/check.sh` fails if either side drifts.

Skills are grouped by their role in a research project. Unless the Platform column indicates otherwise, each skill runs on Claude Code (`/oss:name`), Codex (`$name`), and Antigravity (`/name`). Four aliases start a skill in a preset mode: `/oss:verify` (`replication-package`), `/oss:survey-flow-audit` (`qualtrics-ops audit`), `/oss:paper-review-lite-codex`, and `/oss:model-committee-opus`. Ten other aliases were retired in 2.47.0; name the mode after the skill instead, as in `/oss:vlm-ocr clean` or `/oss:diverge --gemini`.

### Project Setup

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [research-repo](plugin/skills/research-repo/SKILL.md) | All | `/oss:research-repo` | Scaffold a research project around its source library, or audit an existing one. Builds references, intake tools, analysis and manuscript folders, and a review area. |

### Repo Hygiene

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [sitrep](plugin/skills/sitrep/SKILL.md) | All | `/oss:sitrep` | Report where a project actually stands. Reads the handoff and log files the repository keeps, checks live git state, and flags where the documents and the repository disagree. |
| [finished](plugin/skills/finished/SKILL.md) | All | `/oss:finished` | Close a session. Records what changed into the project's own handoff and log, separating verified work from work merely attempted, and reports what was left uncommitted. |

### Workflow & Orchestration

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [orchestrate](plugin/skills/orchestrate/SKILL.md) | All | `/oss:orchestrate` · `$orchestrate` · `/orchestrate` | Run a multi-model workflow. Claude leads on Fable or Opus and sends menial tool calls to Haiku and judgment work to Opus at an effort chosen per task. Codex leads on GPT-6.3 Astra or GPT-6.2 Sol and routes bounded work to Sol and mechanical work to Luna. Antigravity leads from the session's Gemini model and routes work to subagents and workflow scripts. Each can call the other two vendors as blind peers for high-stakes checks; from Claude the default peer is Gemini 4 Carbon, with Codex as the third reading. |
| [advisor](plugin/skills/advisor/SKILL.md) | All | `/oss:advisor` · `$advisor` · `/advisor` | Escalate one decision to an independent second reviewer before committing to an interpretation or completing a task. Your session leads on Opus (or Haiku) and picks the Fable advisor's effort for the question: high by default, xhigh for design decisions or stuck work, max for high-stakes calls. A Fable lead uses `orchestrate`'s peers or the committee. The [Codex counterpart](codex/advisor/SKILL.md) uses Astra with the same ladder, and the [Antigravity counterpart](antigravity/advisor/SKILL.md) uses Gemini 4 Carbon. |

### Ideation

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [research-wayfinder](plugin/skills/research-wayfinder/SKILL.md) | All | `/oss:research-wayfinder` | Plan a study by interview, in rounds of numbered questions that each come with a recommended answer. One sitting takes an idea to a falsifiable question, a question to a full design, or a draft to its reviewer objections, and records the decisions in `decisions.md`. A larger project becomes a decision map in the repository, worked one ticket per session until the design can be pre-registered. Works for a BA thesis or a grant. Adapted from Matt Pocock's grill-me and wayfinder. |
| [diverge](plugin/skills/diverge/SKILL.md) | All | `/oss:diverge` | Before implementing, generate three to five distinct approaches labeled by their differences, then pause for your choice. `--gemini` has Gemini 4 Carbon generate them and the session implement the one you pick. `--codex` uses Codex (GPT-6.3 Astra at xhigh) to generate and implement the selected approach. |

### Research Design

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [conjoint-design](plugin/skills/conjoint-design/SKILL.md) | All | `/oss:conjoint-design` | Design conjoint experiments, including attribute architecture and its implied statistical power. Covers AMCE and AMIE estimation. |
| [conjoint-diagnostics](plugin/skills/conjoint-diagnostics/SKILL.md) | All | `/oss:conjoint-diagnostics` | Check a conjoint design and analysis for integrity, measurement error, external validity, and interpretation. |
| [conjoint-cleaning](plugin/skills/conjoint-cleaning/SKILL.md) | All | `/oss:conjoint-cleaning` | Reshape a Qualtrics conjoint export into analysis-ready long format, with choice mapping, translation, pilot detection, and validation. |
| [survey-design](plugin/skills/survey-design/SKILL.md) | All | `/oss:survey-design` | Write survey instruments. Covers wording, scales, flow, pretesting, respondent burden, and social-desirability mitigation. |
| [qualtrics-ops](plugin/skills/qualtrics-ops/SKILL.md) | All | `/oss:qualtrics-ops` · `/oss:survey-flow-audit` | Operate a live Qualtrics survey through the v3 APIs without disrupting fielding. Covers publish gates, quotas, flow routing, embedded data, panel-vendor redirects, and read-back verification. `audit` (or the alias) performs a read-only pre-fielding audit of consent, required responses, quotas, redirects, anti-bot measures, language arms, and optional browser checks. |
| [survey-data-audit](plugin/skills/survey-data-audit/SKILL.md) | All | `/oss:survey-data-audit` | Audit fielded survey data for registered elements, data quality, bot and AI-automation screening, and sample integrity. Produces an appendix-ready quality report. |
| [cross-national-design](plugin/skills/cross-national-design/SKILL.md) | All | `/oss:cross-national-design` | Design cross-national survey experiments, with per-country power and measurement-equivalence checks. Includes instrument localization. |
| [list-experiment](plugin/skills/list-experiment/SKILL.md) | All | `/oss:list-experiment` | Design and diagnose list experiments, from sensitivity assessment through estimation and placebo checks. |

### Analysis

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [topic-modeling](plugin/skills/topic-modeling/SKILL.md) | All | `/oss:topic-modeling` | Fit structural topic models. Choose topic count by coherence and exclusivity. Covers covariates and reporting. |
| [text-classification](plugin/skills/text-classification/SKILL.md) | All | `/oss:text-classification` | Classify text with LLMs. Covers codebook design, human-in-the-loop workflows, validation, and agreement statistics. |
| [model-committee](plugin/skills/model-committee/SKILL.md) | All | `/oss:model-committee` · `/oss:model-committee-opus` | Have Claude Opus, Gemini 4 Carbon, and GPT-6.3 Astra deliberate toward one decision. They propose independently, critique, revise, and cross-rank under a pre-set rule. `--members claude,gemini` seats two. Fable chairs by default and is not a member. With `--chair carbon` or `--chair astra`, that model chairs and a lower tier takes its member seat. `--chair opus` (or the alias) uses the in-session Opus chair. `--chair sol` uses a GPT-6.2 Sol chair with a GPT-6.1 Sol member. No chair votes. |
| [llm-calibration-logprobs](plugin/skills/llm-calibration-logprobs/SKILL.md) | All | `/oss:llm-calibration-logprobs` | Turn token log-probabilities into per-decision confidence. Measure calibration against human labels with ECE, Brier scores, and reliability diagrams. |

### Corpus Processing

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [vlm-ocr](plugin/skills/vlm-ocr/SKILL.md) | All | `/oss:vlm-ocr` | OCR scanned material in four phases. `triage` inventories the scans, identifies script and language, and shortlists models by script, hardware, and data terms. `evaluate` compares systems on ground truth (born-digital twins where they exist) and gates the bulk run with rules set in advance. `run` builds the vision-language-model pipeline. `clean` removes model artifacts, audits what each cleaning rule deletes, and corrects output with rule-based and LLM passes. Bundles a corpus triage script, a resumable OCR client, and a guide with a SLURM template for Leiden University's ALICE cluster. Name a phase to start there. |
| [doc-to-markdown](plugin/skills/doc-to-markdown/SKILL.md) | All | `/oss:doc-to-markdown` | Read or convert any document in a research workflow. Selects direct reading or conversion, the right converter for the document structure, and whether Markdown is tracked or scratch. |

### Writing & Reporting

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [hypothesis-building](plugin/skills/hypothesis-building/SKILL.md) | All | `/oss:hypothesis-building` | Turn a research question into falsifiable causal hypotheses using DAGs, counterfactuals, equivalence testing, and a stated smallest effect size of interest. |
| [literature-review](plugin/skills/literature-review/SKILL.md) | All | `/oss:literature-review` | Build or audit a literature review. Produces an evidence map, an assessment of the closest prior work, gap verdicts, and a synthesis plan. |
| [narrative-building](plugin/skills/narrative-building/SKILL.md) | All | `/oss:narrative-building` | Draft or audit a paper's introduction from the "why" to the "if-then," while keeping multi-experiment papers coherent. |
| [pre-registration-writing](plugin/skills/pre-registration-writing/SKILL.md) | All | `/oss:pre-registration-writing` | Write a pre-analysis plan. Covers structure, registry choice, analysis strategy, and deviation documentation. |
| [data-management-plan](plugin/skills/data-management-plan/SKILL.md) | All | `/oss:data-management-plan` | Draft or audit a data management plan and the personal-data section of a proposal for NWO, ERC, Horizon Europe, or an institutional template. Covers storage, GDPR handling of survey and text data, text sent to hosted model APIs, retention, sharing, and costs, and marks the answers a data steward or privacy officer must give. |
| [methods-reporting](plugin/skills/methods-reporting/SKILL.md) | All | `/oss:methods-reporting` | Check a methods section against a 45-item reporting checklist from CONSORT, JARS, and DA-RT transparency standards. |
| [paper-tex](plugin/skills/paper-tex/SKILL.md) | All | `/oss:paper-tex` | Typeset a draft as house-style LaTeX from Markdown, Word, or other formats. Builds a PDF and prepares it for a specific journal. |
| [beamer](plugin/skills/beamer/SKILL.md) | All | `/oss:beamer` | Write and check LaTeX Beamer decks for lectures and talks. Covers storyboarding, titles, slide prose, frame and word budgets, layout without overfull boxes, fonts and Korean text, figures, Overleaf source hygiene, and a build-and-contact-sheet QA loop. |

### Figures & Tables

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [figures](plugin/skills/figures/SKILL.md) | All | `/oss:figures` | Design publication-quality figures. Covers chart choice, scales, color, legend order, self-contained captions, and reproducible code. |
| [tables](plugin/skills/tables/SKILL.md) | All | `/oss:tables` | Design publication-quality tables. Covers column order, row grouping, precision, uncertainty, self-contained notes, and reproducible code. |

### Manuscript QA

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [citation-check](plugin/skills/citation-check/SKILL.md) | All | `/oss:citation-check` | Check in-text and reference-list parity, working DOIs, fabrication risk through Crossref and OpenAlex, and citation style. |
| [fact-check](plugin/skills/fact-check/SKILL.md) | All | `/oss:fact-check` | Verify that each in-text claim is supported by its cited source in the project's Markdown knowledge base. Runs citation-check first. |
| [figure-table-audit](plugin/skills/figure-table-audit/SKILL.md) | All | `/oss:figure-table-audit` | Audit finished figures and tables for cross-references, text consistency, accessibility, and links to supplementary and replication materials. |
| [replication-package](plugin/skills/replication-package/SKILL.md) | All | `/oss:replication-package` · `/oss:verify` | Scaffold or audit a replication package. Scaffold creates the folder structure, README, master script, figure/table crosswalk, codebook, license, and pre-release checklist. `audit` checks a finished package and manuscript, including FAIR availability, licenses, persistent identifiers, and reuse conditions. `/oss:verify` runs only the deterministic checks, covering seed, session info, lockfile, machine-specific paths, and committed credentials, plus a clean-room run of the master script against the figure/table crosswalk on explicit authorization. |
| [results-trace](plugin/skills/results-trace/SKILL.md) | All | `/oss:results-trace` | Trace every reported number, in tables, figures, and the running text, to the script line and output file that produced it. Compares the manuscript value with the output, classes each mismatch as rounding, transcription, or substantive, and lists the numbers no code produces. |
| [llm-use-disclosure](plugin/skills/llm-use-disclosure/SKILL.md) | All | `/oss:llm-use-disclosure` | Draft or audit the AI-use statement and the LLM reproducibility appendix. Inventories every model use in the project, separates writing help from use as a research method, reads the target journal's or funder's current policy, and writes what a replicator needs: models, versions, dates, parameters, prompts, and validation. |

### Review & Submission

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [paper-review-lite](plugin/skills/paper-review-lite/SKILL.md) | All | `/oss:paper-review-lite` · `/oss:paper-review-lite-codex` | Run a pre-submission self-audit of your manuscript across argument, numbers, references, writing, figures, and replication. `--gemini` runs Claude and Gemini 4 Carbon independently and cross-checks findings with a confidence column; `--codex` (or the alias) does the same with GPT-6.3 Astra; both together run three cohorts with a ring cross-check. |
| [submission-check](plugin/skills/submission-check/SKILL.md) | All | `/oss:submission-check` | Check a package against the target journal's current rules before upload, or after the office returns it. Quotes each rule with its date, measures the files (length on the journal's own basis, anonymity down to file properties and hidden text, leftovers), compares the title, abstract, and counts across files, and assembles the upload set. The authors submit. |
| [referee-response](plugin/skills/referee-response/SKILL.md) | All | `/oss:referee-response` | Organize and format a response to reviewers. Extract each referee point with severity and type, order revisions by dependency, flag defensible pushbacks as questions, and build the response letter with substantive answers left to you. Never writes the science. |
| [journal-review](plugin/skills/journal-review/SKILL.md) | All | `/oss:journal-review` | Draft a senior referee report on someone else's manuscript. Builds a ledger of the paper's claims, runs parallel finder agents against it, tests their evidence in both directions, and ties each major concern to the claim it reaches. |
### Deliverable pipeline (experimental)

These three skills stand apart from the rest of the library.

Every other skill here enforces a methodological standard: identify the data-generating process
before proposing an estimator, hold a design to its pre-analysis plan, report to APSA, JARS and
DA-RT. These three do not. They manage the **writing project and process** around an output, whatever kind it
is — a talk, a course module, a journal article, a book chapter, or a referee report. The pipeline does not care whether your estimator matches your
design; it cares whether the thing you are writing has a stated audience, a claim, a done-test, and
a record of what changed.

So treat this as adjacent work rather than part of the core. It composes with `research-repo` instead
of competing with it: `research-repo` builds the source and analysis spine (`sources/`,
`references.bib`, `manuscript/`), while `deliverable-open` builds the writing spine
(`deliverable.yml`, `HANDOFF.md`, `planning/`, `inbox/`). Nothing is scaffolded twice. And
`deliverable-lint` sits earlier than `paper-review-lite` rather than replacing it:
it is the cheap, section-anchored pass at any milestone, and it feeds that review at the submission one.

The interfaces here are less settled than the rest of the library and may change
without an alias for the old name. The ideas are borrowed rather than invented — the manifest and
done-test come from how software projects state acceptance criteria, the append-only handoff from
engineering hand-off logs, and the detection-in-parallel, revision-in-series split from how editorial
teams separate finding problems from fixing them. The architecture is written up, with a diagram, in
[`docs/deliverable-pipeline.md`](docs/deliverable-pipeline.md).

The toolchain these skills drive now ships with the library, at
[`plugin/tools/deliverable/`](plugin/tools/deliverable) — the deterministic gate, the run-preparation
and adjudication scripts, and the five kind profiles. It used to live in a separate checkout, so
these skills only worked on the author's own machines.

| Skill | Platform | Command | What it does |
|---|---|---|---|
| [deliverable-open](plugin/skills/deliverable-open/SKILL.md) | All | `/oss:deliverable-open` | Set a piece of writing up as a tracked project. An interview asks who it is for, what it claims, and how you will know it is done, then writes that down along with a handoff file, a planning folder, and a drop box for dictated notes. |
| [deliverable-intake](plugin/skills/deliverable-intake/SKILL.md) | All | `/oss:deliverable-intake` | Turn a dictated or typed braindump into proposed edits to the planning notes, with every statement traced back to what you said. Nothing is applied until you agree to it. |
| [deliverable-lint](plugin/skills/deliverable-lint/SKILL.md) | All | `/oss:deliverable-lint` | Review a draft section by section without rewriting it. Mechanical checks run first and stop the run if they fail; then one reader per section and one over the whole piece. Findings are ranked, tied to a file and line, and honest about what went unchecked. |

---

## Archived skills

Retired skills stay in [`archive/`](archive) and no longer ship with either library: `spawn` (full peer sessions in git worktrees and terminal panes) and `model-council-voting` (a model panel as independent coders with agreement statistics), both archived in 2.35.0, and `presubmit` (a launcher for the standalone [presubmit CLI](https://github.com/scdenney/presubmit)), archived in 2.47.0. The CLI still runs on its own. `research-grill` was archived in the same release, and its interview is now a mode of `research-wayfinder`. `vlm-ocr-alice` is now a reference file inside `vlm-ocr`. The Jev verifier experiment, with its `--route` and `--verify` options, is in [`archive/experiments/`](archive/experiments/jev-verifier).

## Recommended companion skills

Third-party skills this library recommends and builds on, credited, not claimed, and not counted in the badges. From [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT): **grill-me** (a frontier-rounds design interview, the source of `research-wayfinder`'s interview mode, and pairs with `diverge`), **wayfinder** (decision-map planning for software work, the source of its map mode), and **handoff / claude-handoff** (handoff documents for a successor session, the seed of `spawn`). See [RECOMMENDED.md](RECOMMENDED.md) for the full write-up and [`third-party/mattpocock/`](third-party/mattpocock) for pinned, unmodified reference copies.

---

## Contributing

Pull requests are welcome. To add a skill:

1. Write `plugin/skills/<name>/SKILL.md`, following the [skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
2. Leave `disable-model-invocation` out of the frontmatter. Every skill is model-invocable, and `check.sh` fails if the flag is present. Do **not** add `plugin/commands/<name>.md`; a plugin skill already registers as `/oss:<name>`, so a same-named command file is a duplicate menu entry and `check.sh` rejects it. That directory is for alias commands only.
3. Mirror the skill to `plugin/.skills/<name>.md`, byte-identical.
4. Add the shared package at `codex/<name>/` (`SKILL.md` and `agents/openai.yaml`), unless the skill is intentionally platform-specific. Codex and Antigravity both read it, so write it without Codex-only tool names. Add `antigravity/<name>/` only if the body must differ there.
5. Add sources to `SOURCES.md`.
6. Update the catalogs and badges. Install check dependencies with `python3 -m pip install -r plugin/scripts/requirements-check.txt`, then run `bash plugin/scripts/check.sh` and each `plugin/scripts/test-*.py`. CI runs them all.

## License

This project is licensed under [Creative Commons Attribution-NonCommercial 4.0 International](LICENSE). The skills are intended for noncommercial scholarly and educational use.

The `citation-check`, `literature-review`, `figures`, `tables`, and `figure-table-audit` skills remix workflow ideas from [Cheng-I Wu's Academic Research Skills for Claude Code](https://github.com/Imbad0202/academic-research-skills), also licensed CC BY-NC 4.0. The instructions here are rewritten for this repository's open-science and experimental-social-science scope.

The `replication-package` skill adapts the structural conventions in [Yusaku Horiuchi's replication-package-guide](https://github.com/yhoriuchi/replication-package-guide) (the source for single-entry-point, compact vs. build/analyze layouts, figure/table crosswalk, paper-consistency check, correction workflow, and pre-release checklist). FAIR-principle integration and Claude Code/Codex skill packaging are added on top. Harvard Dataverse and other platform-specific upload mechanics are not included. Cite Horiuchi's guide if you publish a package built with this skill.

The `research-wayfinder` skill adapts [Matt Pocock's skills](https://github.com/mattpocock/skills) (MIT): it reworks his `wayfinder` decision map and his `grill-me` interview from software specs to experimental design. (The archived `spawn` skill generalized his `claude-handoff`.) Unmodified reference copies of the originals are vendored under [`third-party/mattpocock/`](third-party/mattpocock) with his MIT license; see [RECOMMENDED.md](RECOMMENDED.md).
