# Changelog

Versions are the `version` field shared by `plugin/.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json`; `plugin/scripts/check.sh` fails if they differ or if this file has no entry for the current version. Earlier history is in commit subjects and in `AUDITS.md`.

## [2.48.2] — 2026-12-30

- **`qualtrics-ops` documents marginal quotas that count completes only.** It gives the logic for age bands on a typed age, single categories, several categories in one cell, and remainder cells, with one quota group per dimension. It also says that a `ForBranching` quota stops nobody unless a flow branch tests it. The Codex and Antigravity version has the same change.

## [2.48.1] — 2026-12-22

Small wording changes for Claude Opus 5.6, after Anthropic's guide of 21 December. No skill is added or removed.

- **`orchestrate` cites Opus 5.6.** Opus 5.6 starts at `medium` effort. Fable remains the better lead for a large team of agents or days of unattended work.
- **`orchestrate` sends visual reading to Opus.** Drawings, screenshots, and rendered pages never go to a Haiku worker. A Fable lead sends them to an Opus thinker.
- **`orchestrate` checks a disagreement before it stops.** A difference between the blind halves is dropped only when a file, a test, or a source settles it, and the synthesis names that check. An unsettled difference still stops the run.
- **`finished` asks for short entries in full sentences.** It used to ask for terse ones, and the guide warns that rules of that kind make Opus 5.6 hard to read. The Codex and Antigravity version has the same change.
- **`MODEL-POLICY.md` records the review.** The Opus effort levels in this library were chosen on earlier models and have not been retested.

## [2.48.0] — 2026-12-16

The experimental deliverable pipeline is archived, which leaves 41 skills. The other skills are unchanged.

- **`deliverable-open`, `deliverable-intake`, and `deliverable-lint` move to `archive/`.** They managed a piece of writing as a project instead of holding it to a methods standard. The skills are in `archive/claude/` and `archive/codex/`. Their scripts, kind profiles, documentation, and test are in `archive/tools/deliverable/`. 2.47.0 is the last version that ships them.
- **Projects that use the pipeline keep their files.** `check_deliverable.py` still works on a `deliverable.yml`. Copy it out of the archive, because its old path under `plugin/tools/` is gone. Until then an installed commit hook reports that it cannot find the script and skips the check.
- **Run the Codex and Antigravity installers again.** They remove the links to the three retired skills.
- **Codex shows only skill names unless you change a setting.** This applies to Codex CLI 0.176.0 and later. `codex/README.md` gives the setting.
- **The README is shorter.** How a skill starts is explained once instead of three times. The catalog has no Platform column, because every skill runs on all three platforms. The version badge opens this file, and a link to a section that no longer exists is gone.
- **Counts:** 41 Claude skills, 41 shared skills for Codex and Antigravity.

## [2.47.0] — 2026-12-15

One new skill and a smaller library. Two skills merge into their neighbors, one is archived, ten alias commands are retired, and an experiment that has ended leaves the skill texts. Every skill now exists on all three platforms.

- **New skill: `submission-check`.** It checks a manuscript package against the target journal's current rules before upload, and again when the editorial office sends the package back. It reads the live author pages and records each rule as a dated quotation with a verdict. A bundled script measures the files: words on the journal's own basis, the authors' names in the text, properties, links, file names, and hidden content, leftovers such as unresolved references, and whether the title, abstract, and word count agree from file to file. A check that could not be made is reported as NOT CHECKED. The skill assembles the upload set and drafts the form answers. The authors log in, answer the declarations, and submit.
- **What the trial runs changed.** Sessions that had not seen the skill tried it before release, on a LaTeX package and a Word package.
  - The first run listed the failures and kept no record of the other rules. One with a condition dropped out: the caption of a figure must say so if AI tools made it. Every rule now gets a row, and a condition that the files cannot settle becomes a question for the authors.
  - A rule can stand only inside a template, such as a fixed sentence for the main text. The skill now reads the instructions in a template as rules. It also opens each place that a completed checklist points to, because the text may not be there.
  - A search of a home page for "closed" and "pause" missed a "winter hiatus", and the record said there was no notice. An empty search no longer counts as evidence that a rule or notice is absent.
  - One run guessed a wrong name in the settings file, and another read the whole script to find the right ones. The skill now lists them.
  - Where a publisher refused automated readers, the run kept those rules as NOT CHECKED, used search extracts only as leads, and asked for the page.
- **`research-grill` is now the interview mode of `research-wayfinder`.** Both skills interviewed the researcher about the same design decisions, from two versions of one list. "Grill me" still starts it. The map template no longer lists a blocked ticket as open.
- **`vlm-ocr-alice` is now a reference file of `vlm-ocr`.** The skill reads it when a run goes to the cluster.
- **`presubmit` moves to `archive/claude/`.** It only installed and started a separate command-line tool. The tool still works on its own, and `paper-review-lite` links to it.
- **Ten alias commands are retired.** The modes are unchanged. Name the mode after the skill:

  | Retired command | Use |
  |---|---|
  | `/oss:diverge-codex`, `/oss:diverge-gemini` | `/oss:diverge --codex`, `--gemini` |
  | `/oss:paper-review-lite-gemini` | `/oss:paper-review-lite --gemini` |
  | `/oss:model-committee-carbon`, `-astra`, `-sol` | `/oss:model-committee --chair carbon`, `astra`, `sol` |
  | `/oss:vlm-ocr-evaluation`, `/oss:vlm-ocr-pipeline`, `/oss:post-ocr-cleanup` | `/oss:vlm-ocr evaluate`, `run`, `clean` |
  | `/oss:fair-check` | `/oss:replication-package`, asking for a FAIR check |

  `verify`, `survey-flow-audit`, `model-committee-opus`, and `paper-review-lite-codex` stay.
- **The Jev options are gone from `orchestrate`, `citation-check`, and `fact-check`.** The experiment has ended. Its runtime and notes are in `archive/experiments/jev-verifier/`, and 2.46.0 is the last version with `--route` and `--verify`.
- **`journal-review` no longer looks for a journal's rule on AI tools.** The check that 2.46.0 added before the manuscript is opened is removed.
- **The installers remove links to retired skills.** `install-codex.py` and `install-antigravity.py` only added links, so a retired skill left a dead one behind. Run the installer again after this update.
- **Counts:** 44 Claude skills, 44 shared skills for Codex and Antigravity.

## [2.46.0] — 2026-12-15

A review of the whole library against the papers it cites, the logged sessions that used it, and the command-line tools as they work in December 2026. It adds no skill and removes none. The two most serious errors were a conjoint power formula that asked for half the sample a design needs, and a referee skill that could start without the user's request.

- **The conjoint power formula is corrected. Recheck any sample size taken from an earlier version.** `conjoint-design` gave the standard error of one level's mean as the standard error of an AMCE, which compares two levels. Its worked example claimed about 80 percent power from 5,917 profiles. The correct figure is 59 percent, and 80 percent needs about 9,800. Detecting an interaction as large as a main effect takes about four times the sample, not twice. The skill now also separates the four-cell contrast that the formula sizes from an AMIE, whose power needs a simulation.
- **Other methods corrections, checked against the cited papers.**
  - `cross-national-design` compares countries with a joint test and marginal means instead of AMCEs (Leeper, Hobolt, & Tilley 2020), and states its minimum-effect threshold on the same scale.
  - `llm-calibration-logprobs` no longer averages log-probabilities over the tokens of a label, because the average rises with label length. It had cited Tian et al. (2023) for the opposite of their finding. Its proper score now sums over all labels, and it points to a design-based correction for regressions (Egami et al. 2023) instead of confidence weights.
  - `list-experiment` states the two assumptions of Blair and Imai (2012), no design effect and no liars. It takes its advice on control lists and placebo items from Agerberg and Tannenberg (2021), and uses the full variance from Blair, Coppock, and Moor (2020).
  - `survey-design` keeps respondents who fail a comprehension check, checks the ethics rule before a pilot, and limits when a survey experiment identifies the population effect. On answer options and page timers it now says what Stantcheva (2023) says.
  - `methods-reporting` and `paper-review-lite` use CONSORT 2025. `hypothesis-building` and `methods-reporting` no longer send readers to EGAP's registry, which closed to new studies in 2023.
  - `topic-modeling` describes what `permutationTest` in `stm` does and the 0/1 treatment it needs. `vlm-ocr` runs its cleanup rules before the LLM pass and restates four results from Kanerva et al. (2025). `qualtrics-ops` tests quota matching, quota blocking, and the vendor redirect separately.
  - Nine quotations in six skills did not match their sources. They are corrected or paraphrased.
- **A dollar amount no longer erases a skill's argument.** Claude Code reads a dollar sign followed by a digit in a skill body as a positional argument and then leaves out the request. `journal-review` gave a price in that form and runs as a subagent that sees only its own body, so it did not know which manuscript to review. Amounts are now written out, and `check.sh` fails on the pattern in any skill or command.
- **The forked review skills fit a subagent.** `journal-review` and `paper-review-lite` no longer ask the user questions or plan a Workflow, which a subagent cannot do. They take choices from the request, use a stated default, wait for their finders, and list open questions at the end. Both judge a robustness sentence by the estimates, not by a lost significance star.
- **`journal-review` looks for the journal's rule on AI tools before it opens the manuscript.** It stops when the review material bars AI tools and the request does not address that. An explicit go-ahead still runs the review. It also leaves a report that is already in the folder alone and writes its own under another name.
- **The Astra pins move to `gpt-6.3-astra`**, released on 11 December at the price of GPT-6.2 Astra. `gpt-6.2-sol` and `gpt-6-luna` are unchanged. The Codex lead check now tests the tier and a minimum release, because its list of exact names refused a session on each new release.
- **Driver fixes.**
  - `codex-peer.sh` writes Codex's answer to `FILE` and the transcript to `FILE.log`. `FILE` used to hold the whole transcript.
  - `codex-peer.sh` and `claude-peer.sh` accept a brief that starts with a dash, such as a bullet list or YAML front matter.
  - The Claude half of `paper-review-lite --codex` in the shared library could not start under the current CLI. It now uses `claude-peer.sh`.
  - The Claude drivers write the answer file only after the call succeeds, and refuse to replace one that has content.
  - Every Claude driver resets the output style, which a nested `claude` inherits even with `--safe-mode`. In a committee the extra blocks would have identified the Claude member in rounds that must be blinded.
- **`deliverable-lint` could report "May ship" without checking anything.** A deck split into part files gave no sections, and zero of zero counted as complete. A listed file without headings is now a section, and one that cannot be read is NOT CHECKED. The run's hash covers every file the lint reads, `ship` needs a lint whose gate passed, and a quote that crosses a line break keeps its finding. The credential scan had also skipped any folder whose name ends like an excluded one, such as `robustness_checks/`.
- **`paper-tex` reports the true result of a build.** A failed build no longer passes because an older PDF is in the folder, an SI that cites nothing builds, and references resolve between the main text and the SI in both directions.
- **`verify_package.py` gives fewer false results.** It had failed a correct package built from the skill's own template, missed master scripts named `master.sh` or `run_all.sh`, and reported checks it had not made as passed. It now reports those as NOT CHECKED.
- **`research-repo` converts the rest after one file fails**, and its scan guard counts characters instead of bytes, so a scanned Korean page no longer passes as text. The Codex version gains the guard that the Claude version had.
- **Session skills.** `finished` adds a dated entry where the handoff file keeps them, and no longer overwrites the state in every file. `sitrep` fetches before it reports whether a branch is behind. Both look for a project's own version in `.claude/skills/` as well as `.claude/commands/`.
- **`citation-check` sends an email address to Crossref only when the user gives one for that purpose.**
- **The Jev sections in `orchestrate`, `citation-check`, and `fact-check` are cut to pointers.** `--route` and `--verify` still work and are documented with the runtime.
- **Paths.** Skills find their own scripts through `${CLAUDE_SKILL_DIR}`, which Claude Code now fills in for plugin skills. The deliverable skills and the paragraph they add to `AGENTS.md` no longer refer to private files.
- **The README explains why a skill may not start on its own.** Claude Code caps the list of skill descriptions at 1 percent of the context window and shows the least-used skills by name only. On a machine with 99 skills, 26 of these 46 had lost their description. `"skillListingBudgetFraction": 0.02` in `settings.json` brought all of them back.
- **Tests.** `test-verify-package.py` and `test-deliverable-lint.py` are new and run in CI. The driver tests cover briefs that start with a dash, the separate transcript, Claude's read-only mode, and failed calls. `check.sh` compares every script and LaTeX template that skills share, and finds `disable-model-invocation` on any line of the frontmatter.
- **Counts:** 46 Claude skills, 45 shared skills for Codex and Antigravity.

## [2.45.1] — 2026-12-02

`qualtrics-ops` corrects what it says about Qualtrics preview, from a pre-launch check of a three-arm conjoint survey. A coauthor reported that the randomized outcome term did not appear and that respondents could see a timer. Neither was a defect in the survey.

- **Full Preview and block preview differ.** Phase H said preview skips embedded-data population. Full Preview runs the survey flow, and on a walk from the first page every arm piped its term. Block and question previews skip the flow, so flow-set embedded data renders blank. JavaScript-set values inside the block still appear. Phase H now says to reproduce a blank pipe in a full Preview before calling it a defect, and to walk the full Preview when the survey is inactive and has no live link.
- **Timing questions show only in preview.** Preview draws each page timer as a metrics box labeled as hidden from the respondent. The skill now says so, because deleting the timers to fix a "visible timer" loses the per-page timing data.
- **Pace the walk past the speeder cutoff.** A scripted walk took 226 seconds against a 300-second cutoff and exited through the speeder branch, so the complete redirect went untested and the vendor redirect received a screen-out hit. Phase H now says to wait on pages until the cutoff is cleared, and to announce redirect hits.

## [2.45.0] — 2026-11-27

Three new skills, on all three platforms. Each was written from primary sources gathered for it and listed in `SOURCES.md`, then run once on a real project by an agent that had not seen it, and revised from what that run found. That is the step `open-text-validation` skipped before 2.40.0.

- **New skill: `results-trace`.** It traces every reported number, in tables, figures, and the running text, to the script line and output file that produced it, compares the manuscript value with the output, and lists the numbers no code produces. `replication-package` checks that a package runs and maps exhibits to scripts; this checks the paper against the outputs one value at a time, which is where in-house review at QJPS found 14 of 24 papers differing from their own code (Eubank 2016). It reads files only and asks before regenerating anything.
- **New skill: `llm-use-disclosure`.** It inventories every model use in a project, separates writing assistance from use as a research method, fetches the target journal's or funder's current policy instead of recalling it, and writes the statement where that policy wants it. For a model used as a method it writes the appendix a replicator needs, following the GUIDE-LLM checklist (Feuerriegel et al. 2026). Twelve publication policies read in November 2026 agree on disclosure and on little else: they differ on the copyediting threshold, on where the statement goes, and on whether generated code, literature search, and illustrative images must be declared.
- **New skill: `data-management-plan`.** It drafts or audits a plan for NWO, ERC, Horizon Europe, or an institutional template from sixteen questions that cover all of them and the Science Europe core requirements. It treats political opinions as special-category data, pseudonymized data as personal data, and text sent to a hosted model API as a transfer to a third party, and it marks the lawful basis and the DPIA question as proposals for the privacy officer to decide.
- **Lessons from the trial runs.**
  - `results-trace`, on a conjoint paper: the most consequential findings were not printed numbers but claims that rest on numbers, such as a stated direction the estimates did not support and a "full sample" the code restricted to one arm. The inventory now takes directional, comparative, and specification claims, and the report has a section for them. Plotting scripts that save only an image left 53 of 67 values with no numeric output of their own, so a value confirmed through another script that computes the same quantity is now traced "indirectly" and the gap is reported. File times were useless after a sync; freshness now comes from `git log`. Mismatch classes take the most serious one that applies.
  - `llm-use-disclosure`, on the same paper: a coding assistant's model is not in the repository, so the skill says where assistants leave traces and marks the rest with explicit placeholders that block submission. A publisher's policy page refused automated access; a dated archive copy counts, a search summary does not, and the statement is still drafted with its placement left open. The kinds gained `review`, for feedback tools and AI-text detectors.
  - `data-management-plan`, auditing an approved NWO plan: the largest findings came from comparing the plan with what the project did, not with its other documents. The audit gained a fourth score, contradicted, for an answer the project's own files disprove, and now checks platform settings, export fields, vendors, and the fielded sample. It also needs a shell, because templates, regulations, and plans are Word and PDF files.
- **Counts:** 46 Claude skills, 45 shared skills for Codex and Antigravity.
- **Not restored:** `open-text-validation` stays in `archive/claude/`. It depends on `opencheck`, an R package at version 0.0.0.9000 with no public source, referenced by a local path.

## [2.44.0] — 2026-11-27

The GPT pins move to GPT-6.2. The currency check for 2.43.0 found OpenAI's latest-model and reasoning guides naming GPT-6.2 Astra for the most demanding tasks and GPT-6.2 Sol for complex work at lower cost, one generation past every GPT pin in the library.

- **`gpt-6-astra` becomes `gpt-6.2-astra` and `gpt-6.1-sol` becomes `gpt-6.2-sol`** in every skill, driver default, alias command, and README row, on all three platforms. The Sol chair's member moves from `gpt-6-sol` to `gpt-6.1-sol`, so the chair still sits one tier above its member. `gpt-6-luna` is unchanged.
- **Verified on this account before the change.** Both 6.2 models answered through `codex exec`. `gpt-6.2-astra` accepted `low`, `xhigh`, and `max` and rejected `none` with the same error as its predecessor, so the drivers' guard now refuses `none` for any Astra model.
- **The Codex lead check accepts both generations.** `check-lead-runtime.sh` allowed exactly `gpt-6-astra` and `gpt-6.1-sol`, so `orchestrate` would have refused to start from a Codex session already on 6.2. It now accepts the 6.2 leads and the previous ones, and prints which mode the lead selects.
- **Effort levels carried over unchanged.** OpenAI's guide starts a new GPT-6.2 integration at `medium`. The library's `high` for a consult and `xhigh` for a cross-check or committee member were set for the earlier generation and have not been re-benchmarked; `MODEL-POLICY.md` says so.
- **Not moved:** the experimental Jev runtime under `experiments/jev-verifier/`, which maps its executors to `gpt-6-astra` and `gpt-6.1-sol` and installs separately. `AUDITS.md` and earlier changelog entries keep the names that were true when written.

## [2.43.0] — 2026-11-27

Gemini joins the skills that consult more than one model. Claude and Gemini are the default pair; GPT is the third member.

- **`model-committee` seats three members.** Claude Opus, Gemini 4 Carbon, and GPT-6 Astra deliberate by default; `--members claude,gemini` seats two. The protocol's rounds are unchanged in kind and generalized in count: every member critiques every proposal, candidates are rotated across ranking prompts (`A B C`, `B C A`, `C A B`), and each member gives a full forced order. A two-to-one split of first places does not decide; the summed weighted scores do, under the same 5% margin. A new Carbon chair (`/model-committee-carbon`) moves the Gemini member to Neon at `xhigh`, as the Astra chair moves the GPT member to Sol. A three-member run is nine member calls plus the chair, up from six.
- **Two protocol fixes from the first three-member run.** A toy committee run end to end (three members, a Gemini chair, a two-to-one split inside the margin, resolved by synthesis) showed a member reporting that the tie rule "was not supplied" because the brief named it without stating it, and one member totaling scores on a 5-point scale while the others used 100. The brief now carries the tie rule in full, and round 3 asks for weighted totals on a stated 0 to 100 scale that the chair recomputes from the score table.
- **`orchestrate`'s default peer is Gemini.** From a Claude lead, `agy-peer.sh` runs the consult and the blind high-stakes cross-check. Codex becomes the third reading: on an irreversible call, on a Claude-Gemini disagreement before it reaches the human, and for `--mode implement`, since the Gemini driver is read-only. `--peer gemini|codex|both` overrides. From a Codex lead, Claude stays the default peer and Gemini is the third.
- **`paper-review-lite --gemini`** runs Claude and Gemini cohorts under the existing cross-model protocol. `--gemini --codex` runs three cohorts and verifies in a ring, so each cohort's findings are checked by one other family and the cost grows by a cohort, not by every pairing. `--codex` alone is unchanged.
- **`diverge --gemini`** has Gemini 4 Carbon generate the approaches; the session implements the selection.
- **Three new alias commands:** `model-committee-carbon`, `paper-review-lite-gemini`, `diverge-gemini`. `check.sh` declares fourteen aliases.
- **`claude-member.sh` has a deadline everywhere.** It ran with no timeout where GNU `timeout` was missing; it now uses the Python process-group timeout.
- **`test-gemini-wrappers.py`** exercises the Gemini driver against a fake `agy` with no model spend: plan mode set, `--disable-slash-commands` absent, the prompt staged in a file, an existing output preserved, exit 124 on timeout, and a failed run for an empty response, a non-SUCCESS status, or a plan file returned in place of an answer.

## [2.42.0] — 2026-11-27

Google Antigravity becomes the third supported platform. `agy` 1.5.18 already discovers `~/.agents/skills`, so it had been loading the Codex twins, including the ones that tell the model to use Codex tools.

- **Shared tree plus overrides.** `codex/` is now the open Agent Skills tree for both Codex and Antigravity. A new `antigravity/` directory holds a full skill only where the body depends on the runtime: `orchestrate`, `advisor`, and `paper-review-lite`. `plugin/scripts/install-antigravity.py` links each skill into `~/.gemini/config/skills`, which Antigravity ranks above `~/.agents/skills`, taking the override where one exists. `--overrides-only` suits a machine that already has the Codex links.
- **The shared twins no longer assume Codex.** 109 `$name` cross-references become plain skill names, since `$name` is Codex's invocation syntax and Antigravity's is `/name`. `journal-review`, `diverge`, `sitrep`, `finished`, and the three deliverable skills name the Antigravity equivalent wherever they named a Codex tool. `codex/orchestrate` and `codex/paper-review-lite` keep `$name`, because Antigravity never loads them.
- **`agy-peer.sh`, a read-only Gemini driver.** It runs `agy -p --model <slug> --mode plan`, refuses to overwrite an output file, and writes a `.meta.json` with the requested slug, the `agy` version, and token usage. Three findings from testing shaped it: a headless run edits files unless plan mode is on, and `--disable-slash-commands` silently turns plan mode off; `agy -p` does not read a prompt from stdin; the JSON envelope does not report which model ran.
- **`claude-peer.sh` is read-only and has a portable deadline.** The Codex-side Claude peer ran without `--permission-mode plan` or `--safe-mode`, and with no timeout at all where GNU `timeout` was missing. It now sets both flags, adds `--no-session-persistence`, and uses the same Python process-group timeout as the Codex drivers.
- **`check.sh` covers what it used to miss.** Plugin and shared skill names must match apart from a declared exception list (`presubmit`); every override needs a shared skill of the same name; copies of one driver must be byte-identical; relative links in every `SKILL.md` must resolve from the skill directory (`check-links.py`); and the README version badge must match the manifests. The badge had read 2.35.1 since October.
- **`MODEL-POLICY.md`** gains a Google section: Carbon, Neon, and Hydrogen, slug-encoded thinking levels, subagent tiers, and the three `agy -p` behaviors above. Gemini 4 Argon is removed on 2026-11-30 and is not routed to.

## [2.41.0] — 2026-11-14

- **`open-text-validation` is withdrawn.** It is not ready for the published library. It moves to `archive/claude/open-text-validation/`, where it stays restorable.

## [2.40.0] — 2026-11-14

- **New skill: `open-text-validation`.** It tests whether a randomized treatment changed what respondents wrote in open-text answers, as a construct or manipulation check, using the split-first protocol of the `opencheck` R package. A study card is registered before any text is read; discovery and codebook work use a discovery fold only; the measurement is frozen into a hashed lock before the estimation fold opens; effects are estimated with placebo constructs and split sensitivity. Covers yes/no presence, 0-9 rating, induced codebooks, pairwise Bradley-Terry scaling, and local, ALICE, and API runs. Claude Code only for now; no Codex twin.

## [2.39.0] — 2026-11-05

- **Every skill is model-invocable.** The 32 Claude skills still carrying `disable-model-invocation: true` drop it, and the 31 matching Codex twins set `allow_implicit_invocation: true`. The flag did more than hide a description: Claude Code rejects a Skill-tool call to a flagged skill unless `/name` was typed as a standalone token in the current turn, so a skill named mid-message, in an earlier turn, by dictation, or from inside a parent skill failed with an error and had to be retyped. 2.37.0, 2.37.3, and 2.38.1 each exempted the skill that had just failed, and `orchestrate` was the fourth to fail; this release ends the per-skill exemptions. `check.sh` drops `CALLABLE` and fails on either side if the flag returns. Descriptions now cost a session about 6,000 tokens; bodies still load only on invocation. The README, `codex/README.md`, the manifests, and `CLAUDE.md` describe the new policy.

## [2.38.1] — 2026-10-29

- **`deliverable-intake` is model-invocable.** Claude Code now rejects a Skill-tool call to an on-demand skill unless `/name` was typed as a standalone token in the current turn, which broke mid-conversation and dictated requests to intake notes. The skill drops `disable-model-invocation`, joins `CALLABLE` in `check.sh`, and its Codex twin allows implicit invocation.

## [2.38.0] — 2026-10-28

Lessons from the successor to reviewer2, [`isitcredible/research_skills`](https://github.com/isitcredible/research_skills) v0.9.3 (MIT), applied to the review skills descended from reviewer2.

- **`journal-review` reviews claims, not personas' issue lists.** Setup writes a claim ledger (verbatim claim, page, `headline` / `supporting` / `peripheral`) that every agent receives. Finders tag each issue with the claims it bears on and stop grading severity; the Chief Reviewer weighs issues by the claims they reach, ties each Major Concern to one, and writes `coverage.md`, which holds the final claim rulings and the disposition of every kept issue. The Reject and Minor Revision rubrics read the claim rulings.
- **The Blue Team tests both directions.** A finder misread is restated when its concern survives the correct reading, not dropped (the old rule dropped any issue with a factual slip in its description, which removed valid attacks with invalid ones). It also enters `ADD` items where the finders erred in the paper's favour, and gives each headline and supporting claim a provisional `holds` / `narrower` / `not established`.
- **Burden rule.** The strongest critique is that the evidence does not establish a claim; "disappears" or "refuted" needs an estimate that excludes the paper's figure, and balance, placebo, and robustness tests count for a claim only if they could have failed. In `journal-review`'s quality rails and `paper-review-lite`'s posture.
- **Robustness-sentence ledger.** Butcher (`journal-review`) and Agent 2 (`paper-review-lite`) classify every "robust to X" sentence against every outcome in the exhibit it cites.
- **Quote check.** `journal-review` extracts the PDF with `pdftotext` and runs an inline script that finds every quoted span of the report in the manuscript text, replacing the manual last-mile lookup.
- **`paper-review-lite`** gains the claim ledger, the burden rule, Agent 10's two-direction check and claim rulings, and two report sections: Headline Claims and Dropped in Verification. Its cross-model mode marks a misread with a surviving concern `RESTATED`.
- **reviewer2 v2.0.0 rules.** Upstream reviewer2's final release (2026-10-26) adds checks that suit refereeing too. `journal-review`'s Breaker and `paper-review-lite`'s Agent 1 ask whether the design recovers the parameter the conclusions invoke; the Blue Team and Agent 10 drop cheap shots (attacks the paper's own text deflects in one line), rest a restated concern only on premises the paper establishes, and audit an empirical defence against the specific mechanism the concern names (new Type H in `journal-review`); the Chief Reviewer demotes issues the authors could answer from their own text; page citations use printed page numbers.
- **`presubmit`** describes CLI 0.2.0, which ports reviewer2 v2.0.0 and four `research_skills` prompt rules: new `--note`, `--note-file`, and `--no-references` flags, web-search billing outside the cost report, and the `temperature` TypeError that pre-0.2.0 checkouts hit on the anthropic 2.x SDK.
- **Lineage.** `journal-review`, `paper-review-lite`, and `presubmit` credit `research_skills` and reviewer2 v2.0.0. Codex twins match.

## [2.37.3] — 2026-10-27

- **`journal-review` is model-invocable.** With `disable-model-invocation: true`, a session asked in plain words to referee a manuscript could not start the skill and had to hand the slash command back to the user. The flag is off, the Codex twin allows implicit invocation, and `check.sh` lists it in `CALLABLE`.

## [2.37.2] — 2026-10-22

- **`research-repo`'s `sources/inbox/` is read as context.** 2.37.1 told agents never to read it, which left notes parked there invisible to work on the knowledge base. The inbox now feeds the knowledge base and wiki as scaffolding that later work builds on; `process-source` still never converts or moves its files.

## [2.37.1] — 2026-10-22

- **`research-repo` adds `sources/inbox/`**, a folder for material to keep but not process (notes, links, screenshots, PDFs not yet worth filing). `process-source` empties `unprocessed/`, so nothing could be parked there. The scaffold tree, `sources/README.md` and `CLAUDE.md` templates, and audit checklist include it. Unlike a deliverable's `inbox/`, which `deliverable-intake` processes, this one is never read.

## [2.37.0] — 2026-10-19

- **Skills that other skills call are model-invocable again.** `disable-model-invocation: true` also rejects a Skill-tool call made from inside a parent skill, so `paper-review-lite` could never reach `methods-reporting` or its design-family siblings. The flag is off for `advisor`, `citation-check`, `conjoint-diagnostics`, `list-experiment`, `methods-reporting`, `replication-package`, `text-classification`, `topic-modeling` and `vlm-ocr`, and their Codex twins allow implicit invocation. `check.sh` keeps the list in `CALLABLE` and fails if either side drifts from it.

## [2.36.2] — 2026-10-18

- **`vlm-ocr` takes in the rest of the Polish run** (the corpus build after the bulk OCR; completes 2.36.1, which was tagged before these came up):
  - `triage`: read every unique scan and keep scope as metadata columns;
  - `evaluate`: store the adjudicated reference as page files;
  - `run`: write a page index of character offsets when pages are joined, which figure extraction and correction links need; give human checkers a page pack (sample design, contents, a full-correction subset);
  - `clean`: check each corpus build against expected counts by category, keep existing rows byte-identical, rebuild from one entry point that reads every row source, and store whole-number columns with blanks as nullable integers;
  - two checklist items for the page index and the build checks.

## [2.36.1] — 2026-10-18

- **`vlm-ocr` and `vlm-ocr-alice` take in the Polish gate** (48 pages of history textbooks 1948–2003, four open models).
  - `vlm-ocr` adds three methods. When neither twins nor human transcriptions exist, build a checked model read: blind readers before any candidate runs, then a scan check of every word two or more models agree against. Check the language of every document, not of the collection. Drop lines a model repeats within a page.
  - `reference/model-routing.md` gets the measured Polish results: Gemma 4 31B best (0.19 % mean CER after post-processing, FP8 equal to BF16), Qwen3.6-35B second, Chandra OCR 2 well behind.
  - `vlm-ocr-alice` adds the ALICE lessons from that run:
    - a second vLLM environment for CUDA 13 builds, with the `uv` index flags, and `pymupdf` installed for the client;
    - `VLLM_USE_FLASHINFER_SAMPLER=0`, since FlashInfer's start-up compile needs an `nvcc` that ALICE lacks;
    - client exit code 2 shown by SLURM as FAILED;
    - measured FP8 throughput for a dense 31B model on A40s and A100s.
- **And the Polish bulk run** (Gemma 4 31B FP8, 48,390 pages, 17–18 Oct 2026):
  - `vlm-ocr` `run`: re-read pages still cut off after the retry at 300 dpi, and what that yielded (21 of 91).
  - `vlm-ocr` `clean`: trim sentence-length loops by period, with the three variants that escaped exact matching (counting-up numbers, a case switch, one garbled copy) and the adjacency rule that keeps legitimately repeated sources.
  - `vlm-ocr-alice`: the two-GPU-per-user limit on the public A100s; moving a slow retry pass from the A40s to an A100; bulk throughput.
  - `reference/model-routing.md`: the gate pages re-scored from the bulk output.

## [2.36.0] — 2026-10-17

- **`vlm-ocr` gains a `triage` phase and the lessons of a production run.** The skill now starts by inventorying the scans and establishing script and language before any model is compared. Its sources are a 2026 run of about 36,600 pages of Korean school textbooks (1950s–2010s) with Qwen3.6-35B-A3B-FP8 on Leiden's ALICE cluster, the earlier 9-model comparison, and a literature sweep of current models and per-script evidence.
  - **`triage`** detects invisible earlier OCR layers, two-page spreads and `/Rotate` flags. It reads script and language from contact sheets, a Unicode script count and GlotLID, routes to a dated model shortlist by script, hardware and data terms, and searches for born-digital twins as free ground truth.
  - **`evaluate`** scores twins on aligned spans with coverage, and gates the bulk run with decision rules written before the results. It adds a second reader from another model family and a spelling-modernization count. The gate found that the model rewrote 1950s spellings in modern form, which no CER figure showed.
  - **`run`** switches to page-level resume, one server per GPU and deterministic decoding with one retry for loops. It also covers turning thinking off in hybrid models (Ollama's plain `qwen3-vl` tag is the thinking build), `/Rotate`-aware rendering, splitting spreads, and starting at 200 dpi.
  - **`clean`** gains a section on auditing every rule that deletes text. A generic tag stripper, a positional running-head rule and a junk filter had each silently removed real text from the corpus. The section also covers removing model placeholders until a scan of the corpus finds none, storing NFC with CJK compatibility ideographs protected, and pinning tokenizer versions.
  - **Tesseract is removed** as baseline and script detector; a small document-OCR specialist is the cheap baseline.
  - **New bundled files:** `scripts/triage.py` (inventory, contact sheets, script and language profile), `scripts/ocr_client.py` (resumable page OCR against any OpenAI-compatible endpoint; a page counts as done only under the same model, prompt, dpi and decoding settings, and the exit status separates failed pages from pages to review), `reference/model-routing.md` (dated model shortlist by script and hardware tier), and a production book-page prompt in `reference/prompt-and-schema.md`.
- **New skill `vlm-ocr-alice`**, on both platforms. It covers running the GPU part of a `vlm-ocr` pipeline on Leiden University's ALICE cluster:
  - when a corpus needs ALICE, and which partition fits which model, with measured pages per hour;
  - storage, a pinned vLLM environment, and offline weights;
  - staging, a gate job with chained bulk jobs, and monitoring by email rather than polling;
  - the cluster's failure modes (port collisions, stale compile caches, MIG device counting, slow model loads).

  It ships `scripts/serve_and_ocr.slurm`. Counts: 43 Claude skills, 42 Codex skills.

## [2.35.1] — 2026-10-08

- `conjoint-design` gave a Type S risk of about 1 in 18 and an exaggeration ratio of 1.5 at 50% power. Gelman and Carlin's design calculation puts the sign risk at 50% power near zero and the exaggeration at about 1.4 times; the bullet now gives the calculation at 50%, 17%, and 8% power and asks for the design analysis to rest on a plausible effect size rather than a pilot estimate.
- Links that broke outside the skill's own folder are fixed. The `reference/` links in `conjoint-diagnostics`, `diverge`, `hypothesis-building`, and `methods-reporting` are now plain-text paths in the skill's directory; the three deliverable skills link the pipeline guide on GitHub, since `docs/` does not ship with the plugin; and the architecture and pipeline diagrams load from absolute URLs, so they render from the flat mirrors too.

## [2.35.0] — 2026-10-08

- **Orchestration uses Haiku for menial work and Opus at a per-task effort for judgment.** `orchestrate` now sends search, collection, extraction, lookups, and bulk edits from a frozen spec to Haiku at `medium` (`low` only for a single lookup, since Anthropic notes `low` makes Haiku 5.5 more likely to skip a search or a check), and anything needing judgment to Opus at an effort chosen per unit (`low`, `medium`, `high`, or `xhigh` for the blind high-stakes line). Sonnet leaves the default routing. A Fable lead runs at `xhigh` (was `max`), following Anthropic's guidance to start Fable 5.1 at `high` and step up for capability-sensitive work. Model and effort are set per call on `Agent` and in Workflow `agent()` options, so the bundled `deep-reasoner`/`fast-worker` definitions and the Setup copy step are gone. The skill was also cut for clarity (306 → about 230 lines). The Jev route map, its tests, and its docs propose Haiku workers and an `xhigh` Fable lead to match.
- **The advisor's effort is chosen per question.** The caller picks Fable's effort for each consult (`high` by default for completion checks and bounded questions, `xhigh` for interpretation and design decisions or stuck work, `max` for high-stakes, hard-to-verify calls) and says which in one line; `fable-advisor.sh` now defaults to `high` instead of `max`. The skill points to the native `/advisor fable` first. The Codex advisor uses the same ladder for Astra (`sol-advisor.sh` defaults to `high`).
- **Codex model IDs move to GPT-6.** `gpt-6.1-sol` replaces `gpt-5.6-sol` (Sol lead, demanding and bounded workers, the `-astra` committee member) and `gpt-5.6-terra`; `gpt-6-luna` replaces `gpt-5.6-luna` for mechanical work, at OpenAI's starting effort of `high`; `/model-committee-sol` uses a `gpt-6.1-sol` chair with a `gpt-6-sol` member. Updated in `MODEL-POLICY.md`, the Codex `orchestrate` tiers and lead gate, the committee, the wrappers' tests, and both READMEs.
- `codex/orchestrate/scripts/claude-peer.sh` passed effort through a `CLAUDE_EFFORT` environment variable that the Claude CLI ignores, so the Codex-to-Fable peer always ran at the session default. It now passes `--effort`.
- **Archived `spawn` and `model-council-voting`.** Both move to `archive/claude/` and `archive/codex/`, outside the shipped libraries, and every cross-reference is removed. Counts: 42 Claude skills, 41 Codex skills.
- **Library-wide clarity pass** against Anthropic's current prompting guidance (Opus 5.5, Haiku 5.5, Fable 5.1), Claude Code's skill and CLAUDE.md best practices, and OpenAI's "Rethinking skills and prompts for GPT-6 Astra" and Using GPT-6 guide. Across both libraries: shorter third-person descriptions that say when to use the skill; cuts to verify-your-work lines, blanket bold and capitals, restated sections, and redundant checklists; "always ask" steps removed where nothing irreversible is at stake; methodological requirements kept. `qualtrics-ops` and `replication-package` are now under 500 lines. `topic-modeling` and `text-classification` lead with the analysis-setup decisions, with the batch-pipeline material kept as a short adaptable pattern. `paper-review-lite`, `journal-review`, and `deliverable-lint` route lookup and checklist roles to Haiku and judgment roles to Opus at a stated effort; `deliverable-lint`'s budget allowances are re-priced for Haiku 5.5 and Opus 5.5. Method fixes surfaced by the pass: `conjoint-design` compares subgroups with marginal means and their differences rather than subgroup AMCEs (Leeper, Hobolt & Tilley 2020), and its repeated-task reliability figure now matches `conjoint-diagnostics` (about 77%); `cross-national-design` adds measurement-invariance testing before cross-country comparison of scale outcomes (CCSG 2016); `journal-review` states Fable's price as 2.5 times Opus. Dead links that did not resolve from the flat mirrors were turned into plain text.

## [2.34.0] — 2026-09-30

- **New skill `beamer`**, on both platforms. It sets house rules for LaTeX Beamer decks (lectures, seminars, talks) and a build-and-QA loop, drawn from the author's own Overleaf edits to course decks and from published slide-design guidance: the Beamer user guide, Alley, Goldsmith-Pinkham, Head, Brown's Sheridan Center, and Mayer. It covers storyboarding before LaTeX, short titles, slide prose, frame and word budgets, roadmap times that add up, layout fixes for overfull boxes, fonts loaded by filename, Korean through xeCJK, colorblind-safe color, reproducible figures, Overleaf source hygiene, notes kept out of the deck source, and a contact-sheet check. Like every skill, it is on demand. A course skill supplies facts and structure, and `beamer` supplies the craft.
- **Experimental Jev verification and routing, opt-in only.** `citation-check`, `fact-check`, and `orchestrate` take `--verify`, and `orchestrate` also takes `--route`. Without these arguments the skills behave as before and make no Jev call. The runtime is a separate bundle under `experiments/jev-verifier/`, installed with its own `install.py`, and it is not part of the plugin. A missing runtime or API key reports the check as blocked and never falls back to a mock. `orchestrate` also gains a topology table for choosing between the lead, subagents, a Workflow, a one-shot peer, and a spawned peer. Setup is in `docs/jev-verifier-claude-code.md`. CI now runs the Jev tests and the Codex routing test.

## [2.33.0] — 2026-09-23

- **Claude models are named by alias, not version, so Opus 5.5 takes effect everywhere.** `model-committee`'s `claude-member.sh` defaulted to `claude-opus-5` on both platforms, which kept the Claude member on Opus 5 after Opus 5.5 shipped at a lower price. It now defaults to `opus`, and the chair table uses `opus` and `fable`. Claude Code resolves these aliases to the current release (`opus` → `claude-opus-5-5` on 2026-09-23). The committee skill says how to record the resolved version, and `MODEL-POLICY.md` states the alias rule.
- `orchestrate` mapped only "Claude Opus 5" to Opus-lead mode, so an Opus 5.5 session fell to the "cannot identify" branch and printed a misleading notice. Any Opus version now takes Opus-lead mode, and any Fable version Fable-lead mode.
- Version numbers are removed from model names in the advisor, journal-review, paper-review-lite, model-council-voting, and orchestrate prose and diagrams, the committee commands, the README, and the plugin and marketplace descriptions. `journal-review` no longer quotes Opus 5 pricing. Opus 5.5 needs no other change: no skill disables thinking, sets `budget_tokens`, forces `tool_choice`, or uses the retired computer-use tool.
- Correction to 2.27.0: that entry credited "six months of invocation evidence" for the on-demand set. A later count of Skill-tool invocations showed `orchestrate`, which 2.27.0 hid, was the most-invoked skill. The set rested on side effects and on docs that already required explicit invocation.

## [2.32.2] — 2026-09-18

- **`spawn` now pins the peer's model and effort.** A peer starts on the user's configured default model, not the lead's, and the skill mentioned the `--model` flag only in a gotcha, so leads skipped it and a Fable lead would spawn a Sonnet peer. The skill now takes `--model` and `--effort` in its argument hint, resolves them in a fixed order (the user's request, else the lead's own model), and shows the flags on the herdr, tmux, and `claude --bg` launch lines. Codex peers take `-m <model>` and `model_reasoning_effort`. The gotcha is rewritten as a recovery step: read the status line, stop, restart with the flags.

## [2.32.1] — 2026-09-18

- `deliverable-open` still described the pipeline as using "the `session` skill's `/sitrep` and `/finished`". 2.31.0 split that skill into `sitrep` and `finished`; the paragraph now names them. A user-level launcher copied from the old wording failed with `Unknown skill: session`.

## [2.32.0] — 2026-09-17

- **The deliverable toolchain now ships with the library**, at `plugin/tools/deliverable/`: the deterministic gate, the run-preparation and adjudication scripts, the hook installer, and the five kind profiles. `deliverable-open` and `deliverable-lint` previously drove scripts from a separate `project_hygiene` checkout that existed on two machines and was published nowhere, so anyone installing the plugin got three deliverable skills of which two could not run. They now resolve `$DTOOL` from `$DELIVERABLE_TOOLS`, `${CLAUDE_PLUGIN_ROOT}/tools/deliverable`, a repository checkout, and only then a legacy `project_hygiene`. `check.sh` asserts the toolchain's layout, because `lint_prepare.py` resolves kind profiles relative to its own directory and the two directories must stay siblings.
- The old location keeps working. `project_hygiene/scripts/` now holds relative symlinks into the library, so the seven repositories and the installed git hooks that hardcode those paths keep resolving against a single copy rather than a fork. `install-hooks.sh` probes the bundled location first and the legacy paths last.
- **The deliverable pipeline is marked experimental and moved to the end of the catalog.** It is the one part of the library that does not enforce a methodological standard. It manages the writing project around an output, and only one of its five kinds is a research paper; the others are talks, course modules, book chapters, and referee reports. The section now says so, states that it composes with `research-repo` rather than competing with it and sits earlier than `paper-review-lite` rather than replacing it, credits the ideas it borrows, and warns that its interfaces may change without an alias. The three table entries are rewritten in the plain register the rest of the catalog uses.
- The three deliverable skills were listed as Claude-only. All three ship a complete Codex package, and the skills site already showed them as both, so the README was the wrong half of that contradiction. Corrected, and the Platform column audited in both directions across all 43 skills.

## [2.31.0] — 2026-09-17

- **Every skill is now on demand.** The eleven Claude skills and seventeen Codex skills that still matched implicitly now carry `disable-model-invocation: true` and `policy.allow_implicit_invocation: false` respectively. Nothing loads from context and nothing is suggested unprompted, so an idle session carries none of the library. The two platforms had also drifted apart on which skills matched implicitly (`tables`, `narrative-building`, `text-classification`, and `paper-tex` fired on Codex but not on Claude); they now agree because neither fires. `check.sh` asserts the flag on both sides.
- **The duplicate slash commands are gone.** Claude Code registers a plugin skill as `/oss:<name>` by itself, so the per-skill wrapper in `plugin/commands/` had been registering a second, identical menu entry for every skill, one showing the SKILL.md description and one showing only the H1. The 41 colliding wrappers are removed. `plugin/commands/` now holds only the eleven alias commands. `check.sh` asserts the inverse of what it used to: no command may share a skill's name, and every command must be a declared alias.
- **New skills `sitrep` and `finished`** under a new Repo Hygiene category, on both platforms. `sitrep` reports where a project actually stands, reading whatever handoff and log files the repository keeps, checking live git state, and flagging where the two disagree. `finished` records what changed into those same files at session close, separating verified work from work merely attempted. Both defer to a repository's own `.claude/commands/` or `.codex/prompts/` file when one exists. Claude 43 skills, Codex 42.
- `check.sh` hardening: the executable-bit assertion now globs every bundled `.sh` under `plugin/skills/` and `codex/` instead of checking five hardcoded paths, so a newly added helper is guarded the day it lands.
- **`deliverable-open` and `deliverable-lint` no longer hardcode a machine path.** Both pointed at `~/Documents/GitHub/resources/project_hygiene`, which does not exist on a Linux box where the directory is `github`, so the skills failed outright there. They now resolve `$GH`, `$RES`, and `$HYG` from `$OSS_GITHUB_ROOT` and both casings, and stop with a clear message when none exists instead of guessing.
- **`replication-package` can now verify a package instead of only reading it.** A new bundled `scripts/verify_package.py` checks seed, session info, lockfile, machine-specific absolute paths, and committed credentials, and hashes the data directory. With `--run` it copies the package to a temporary directory, executes the master script, and compares what appeared against the figure-table crosswalk. Execution is off by default and Step 6b requires explicit user authorization before it, because it runs code the package's author wrote. A declined or impossible run is recorded as NOT CHECKED rather than passed.
- **`/oss:verify`**, a new alias command, runs `verify_package.py` on its own: the fast "does my analysis still work and does it produce what I claim" pass, without the package grade, the FAIR block, or the audit report. `paper-review-lite` now runs the static tier automatically in orientation and hands the result to its Numbers and Replication Archive agents, which otherwise can only compare a manuscript against itself. A table that disagrees with what the code now produces is invisible to nine agents reading carefully, because the truth is not in the manuscript. Execution still needs explicit authorization everywhere it is offered, and on Claude that authorization is an `AskUserQuestion` prompt rather than a line of prose, because a clean-room run can take a long time and a question buried in a paragraph is easy to scroll past. Codex keeps the prose form, having no such tool.

- `check.sh` now covers bundled `.py` as well as `.sh` (tracked mode plus a compile check) and asserts the 1024-character description cap. Both caught live bugs: `paper-tex`'s `format_paper.py` was tracked `100644` on both platforms despite declaring a shebang, and `codex/research-grill`'s description was 1086 characters.


## [2.30.0] — 2026-09-14

- Three redundant alias commands removed: `/oss:fable-orchestrate`, `/oss:opus-orchestrate`, and `/oss:model-committee-fable`. The two orchestrate aliases only forced a lead that `/oss:orchestrate` already detects from the session model, and both told the user not to force it on a session running something else, so they were useful only in the case they warned against. `/oss:model-committee-fable` named the chair that `/oss:model-committee` already uses by default. `--lead fable|opus` still overrides detection. The skill count is unchanged at 41 Claude and 40 Codex; only commands were removed.
- README and `codex/README.md` corrected: the Codex library is 40 skills, not 37, in the platform table and the badge.

## [2.29.1] — 2026-09-09

- Copyedit pass over every skill description, the README skill tables and prose, and the pipeline guide, under the house rules (no em dashes or arrows, no colons or semicolons in running prose, one term per concept, no filler). Quoted trigger phrases, skill and model names, and code spans are unchanged, so triggering is unaffected. `research-grill` and `research-wayfinder` now sit under Ideation in the README.

## [2.29.0] — 2026-09-09

- Deliverable pipeline, three new Claude skills (41 total). `deliverable-open` interviews the author in rounds and writes the house files for a unit of work with a deadline and an audience: `deliverable.yml` (audience, deadline, claim, done-test, sources of truth, logical sections, which deterministic checks apply, a night-shift opt-in that defaults off), an append-only `HANDOFF.md`, a numbered `planning/` wiki, an `inbox/` for dictated braindumps, and for a talk the house deck template. `deliverable-intake` turns captures (inbox files, or chosen entries from the macwhspr dictation log) into one unified diff against the wiki, classifying and tracing every statement, leaving uncertain names and citations UNRESOLVED, and applying decisions only on assent. `deliverable-lint` is the whole-deliverable editorial review, detection only: the deterministic gate first and stop on failure, one Sonnet finder per section in parallel, one Opus global pass, adjudication with verified anchors, evidence-backed fabrication flags, and honest NOT-CHECKED coverage under a dollar budget; it never rewrites (that stays with `sci-edit manuscript`, serial and guarded).
- All three pipeline skills are on-demand (typed by name; the repo's `AGENTS.md` says when): auto-triggering was tried for intake and lint on 2026-09-09 and reverted the same day at the user's request. A manifest `knowledge_base:` field (a `research-repo` `sources/md/`) makes the gate warn on cited works with no source file, routes intake's unknown sources to `process-source`, and gives lint a fourth finder question, claim support against the source text.
- Codex parity, designed jointly with a Codex session on 2026-09-09: the manifest routing block is vendor-neutral (`agent:`), both vendors read the same session-start context from `project_hygiene/scripts/deliverable_context.py` (Claude via its SessionStart hook, Codex via an `AGENTS.md` paragraph) and write identical lint files through `lint_adjudicate.py`; the Codex library gains the same three skills. `check_deliverable.py ship` now refuses a release when the latest lint is stale or has an open P0. Intake never edits an existing HANDOFF entry; rejected lint findings live in `08-open-questions.md`.
- Lint contract, after the Codex review: `lint_prepare.py` reserves the run directory, freezes the input hash, and writes every worker input and the JSON output contract; `lint_adjudicate.py` keeps the frozen hash, marks a run stale, counts a section as checked only with full required coverage, downgrades unevidenced P0s, and derives the verdict from four conditions; `check_deliverable.py ship` blocks on a missing, stale, incomplete, or P0-carrying lint unless `--no-lint` is recorded in the receipt.
- Kind profiles (`project_hygiene/kinds/{talk,paper,module,chapter,review}.md`): interview, manifest defaults, lint questions, ship step, related skills per kind; one wiki per piece of research, one manifest per deliverable, one profile per kind.
- `docs/deliverable-pipeline.md` explains the architecture (principles, steps, files, kind profiles, integration with the rest of the library, the two-vendor setup, the commons) with a diagram that the three skills also show.
- The gate the skills call is `check_deliverable.py` in `scdenney/project_hygiene` (citations against the bib, Crossref and OpenAlex with a per-deliverable cache and an accept-with-note path; number snapshots; Jekyll facts and leaks; deck text budgets; credential and prose-tell scans; build; release receipts), installed as a tracked pre-commit hook by `install-hooks.sh`.

## [2.28.2] — 2026-09-08

- `paper-review-lite` calibrated for a Fable 5.1 lead. The orchestration effort rule now covers both leads (medium sustained, high for the Phase 4 adjudication). When Fable leads, Agent 1 (Content & Argument) runs on Fable at high instead of Opus, since it is the one Red Team dimension where reasoning quality dominates reading volume; Agents 2, 6, 7 stay on Opus and the mechanical agents on Sonnet. Agent 10 then checks Agent 1's findings on Opus and the rest on Fable so checker and checked never share a model.
- New `--codex-effort <low|medium|high|xhigh>` argument (default `xhigh`) for `--codex` mode and the `paper-review-lite-codex` alias sets the reasoning effort for every Codex call in the run.

## [2.28.1] — 2026-09-08

- `spawn` re-verified by a live dry run on herdr 0.9.0 (protocol 22, Claude hook v9, Codex hook v8). Four observed changes are now documented in the Claude and Codex skills: `agent start` exits 1 with `agent_not_ready` while a fresh peer sits on the workspace-trust dialog (the peer is running; clear the dialog and poll `agent explain` for `idle` before prompting, since the agent record lags the screen); checkouts are named `spawn-<slug>` rather than `worktree-<adjective>-<noun>-<hex>`; `workspace close` on a source workspace is refused with `workspace_group_close_required` while worktree workspaces are open and `--group` closes the group without removing checkouts; `worktree` commands gained `--trust-repository` and `--focus|--no-focus`. A note records that `herdr machine add` aggregates remote servers in the client but the `agent`, `worktree`, and `workspace` CLI still address only the local server, so peers stay local.

## [2.28.0] — 2026-09-05

- Codex `$orchestrate` now detects and accepts either an active GPT-6 Astra or GPT-5.6 Sol lead. Astra remains the preferred lead and keeps compact hard reasoning in-session. Sol-lead mode retains decomposition, coordination, integration, and verification while escalating unusually difficult units to Astra; both modes route bounded and mechanical work to Terra and Luna and can use a Claude peer.
- The fail-closed runtime gate still rejects missing metadata, reroutes, and unsupported lead models. Regression tests cover both accepted leads, a rejected Terra lead, missing effort, and reroutes under Astra and Sol.

## [2.27.0] — 2026-09-05

- On-demand skills. Twenty-seven of the 38 Claude skills now carry `disable-model-invocation: true`: they add nothing to a session until invoked by name, and Claude does not auto-trigger them. The auto-triggering core is citation-check, doc-to-markdown, fact-check, figures, literature-review, paper-review-lite, qualtrics-ops, referee-response, replication-package, research-repo, and spawn (kept visible because orchestrate and research-wayfinder call it). The set comes from six months of invocation evidence plus the six skills whose docs already require explicit invocation. A hidden skill still loads through its alias commands (verified: `/oss:model-committee-opus` reaches `model-committee`). Always-on cost in a research session falls from about 9.9k to about 3.4k tokens.
- Codex library: sixteen skills gain `policy.allow_implicit_invocation: false` on the same evidence rule — conjoint-cleaning, conjoint-design, cross-national-design, doc-to-markdown, list-experiment, llm-calibration-logprobs, methods-reporting, model-council-voting, qualtrics-ops, referee-response, replication-package, research-grill, research-wayfinder, survey-data-audit, topic-modeling, vlm-ocr — and `codex/README.md` marks them invoke-by-name. The two platforms differ because their evidence differs.

## [2.26.0] — 2026-09-05

- Default demanding Codex peer, advisor, ideation, manuscript-review, committee-member, and orchestration routes to GPT-6 Astra. Keep Terra/Luna work roles, the explicit Sol committee chair, and the legacy `sol-advisor.sh` entrypoint.
- Codex orchestration preserves the selected Astra effort; the runtime gate checks model identity and reroutes without requiring xhigh. Sol/high handles demanding separable work, Terra/medium bounded work, and Luna/low mechanical work. Use native worker model overrides when exposed, and base nested-call availability on actual permissions. Remove outdated blanket claims about headless execution, fixed subagent schemas, and guaranteed model independence.
- Preserve existing CLI output files, publish advisor/committee results only after success, validate effort and timeout values, and enforce deadlines on macOS and Linux using Python 3.
- Add offline wrapper regression tests and CI; extend package checks to strict YAML, helper syntax, and tracked executable modes. Install check dependencies with `python3 -m pip install -r plugin/scripts/requirements-check.txt`.
- Document reusable migration practices in `MODEL-POLICY.md`; retain frozen research examples and add compatibility gates for classification and logprob workflows.
- Include Codex changes in the AI for Research notification trigger. Existing site descriptions still require editorial updates; the sync script deliberately preserves them.
- Premier models chair. `model-committee` now defaults to the Fable 5.1 chair, distinct from both member models. `/model-committee-opus` keeps the cheap in-session Opus chair; `/model-committee-astra` adds the GPT-side mirror (Astra chairs, the GPT member steps down to Sol). `/model-committee-fable` is an alias of the default; `/model-committee-sol` is retained as legacy.
- `codex-peer.sh` gains a `cross-check` mode and an effort ladder: `consult` defaults to `high`, `cross-check` and `implement` to `xhigh`; `--effort` still overrides per call.
- `advisor` is documented as an escalation from a working model up to Fable and refuses to run from a Fable session, since a second Fable is not a check; a Fable lead goes cross-vendor through `orchestrate`'s Astra peer or the committee instead.

- Add an idempotent Codex skill installer with dry-run and conflict reporting; preserve existing paths and document discovery and explicit invocation. Add installation regression tests.

## [2.25.1] — 2026-09-02

`spawn` corrected after a live dry run on herdr 0.8.0: `--cwd "$PWD"` is mandatory on `worktree create` and `worktree open` (herdr resolves the repository from the calling workspace, and the bare form checked out an unrelated repository); a fresh peer always blocks first on Claude Code's workspace-trust dialog and needs `agent send-keys`, which the `auto` classifier may refuse; `agent explain` prints five text lines with the detection rule, not a hook/screen label; `wait` can settle on `done` while `explain` says `idle`; `worktree remove` succeeds without `--force` on a running peer; the fold-back checklist now also closes the source workspace `worktree create` opens and removes the empty per-repo directory.

## [2.25.0] — 2026-09-02

Consolidation release: 43 skills become 38. Every pre-2.25 skill name still resolves; the absorbed names are alias commands that call the merged skill with its mode forced (`plugin/commands/<old-name>.md`, whitelisted in `check.sh`).

### Merged

- `orchestrate` replaces `fable-orchestrate` and `opus-orchestrate`. The skill reads the session model from the system prompt and takes the Fable 5.1 or Opus 5 lead role; `--lead fable|opus` and the two alias commands force it. `codex/46-orchestrate` is renamed `codex/orchestrate`.
- `paper-review-lite` absorbs `paper-review-lite-codex` as `--codex` cross-model mode; the drifted copies of the review specification are reconciled into one.
- `diverge` absorbs `diverge-codex` as `--codex` mode.
- `qualtrics-ops` absorbs `survey-flow-audit` as the read-only `audit` mode. The Codex twin is rebuilt from the plugin version, which carries four correctness fixes from August 2026 that had never been ported.
- `vlm-ocr` replaces `vlm-ocr-evaluation`, `vlm-ocr-pipeline`, and `post-ocr-cleanup` as one skill with `evaluate`, `run`, and `clean` phases.
- `replication-package` absorbs `fair-check` as a FAIR block inside its `audit` mode.

### Added

- `research-grill`: a rounds-based research interview (idea → question, question → design, design or draft → reviewer objections) with plain-language questions, a recommended answer each, facts fetched rather than asked, and every settled decision written to a wayfinder ticket or `decisions.md`. Student-safe. Credited to Matt Pocock's `grill-me`.
- `referee-response`: author-side response to peer review. Extracts every referee point, orders the revision by dependency, flags defensible pushbacks as questions, and builds the response letter with the substantive answers left to the author. Never writes the science.
- `text-classification` gains a resumable batch pipeline and rule-based baseline section (from the retired personal `llm-classification-audit`).
- `check.sh` asserts that both manifests state the directory skill count, that their versions match, and that this file has an entry for the version.

### Changed

- Model currency: "Fable 5" is "Fable 5.1" wherever it names the current model. Literature citations to older models are untouched.
- `journal-review` Phase 5 no longer depends on a personal `~/.claude/skills/sci-edit` install; it uses the linter when present and otherwise runs an inline tell-removal pass.
- `research-wayfinder` and `diverge` point at `research-grill` for the pre-planning interview instead of the third-party `grill-me`.
- Seventeen terse skill descriptions gained a "use when" half so the skill selector triggers on the task, not only the topic.
- Skill counts reconciled across README, both manifests, and the Codex README.

## [2.24.0] — 2026-08-17

- `doc-to-markdown`: read or convert PDFs and office documents, routing scanned material to the OCR skills and bulk intake to `research-repo`; the conversion script hardened.
- `qualtrics-ops`: five correctness fixes from live fielding (compound quota logic, EmbeddedField verdict and Cross quotas, EndSurveyOptions/QuotaMet at build time, ActionInfo as the quota trigger).
- Codex variants for the 2.23.0 skills.

## [2.23.0] — 2026-08-12

- Three new skills: `qualtrics-ops`, `survey-flow-audit`, `survey-data-audit`.

## [2.22.0] — 2026-08-08

- Audit pass recorded in `AUDITS.md`: `model-committee` chair variants collapsed into one skill with `/model-committee-fable` and `/model-committee-sol` aliases; 26 descriptions rewritten with a "use when" half; hub-and-spoke wiring for the text-analysis skills.
