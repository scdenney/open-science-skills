---
name: llm-use-disclosure
description: Drafts or audits the AI-use statement and the LLM reproducibility appendix of a manuscript or proposal. Inventories every use of a language model in the project, separates writing assistance from use as a research method, fetches the target journal's or funder's current policy, places each disclosure where that policy wants it, and writes the appendix a replicator needs, with models, versions, dates, parameters, prompts, and validation. Use before submission, when a journal questionnaire asks about AI use, when a manuscript uses a model for coding, classification, OCR, or synthetic data, or when a co-author asks what must be declared. Codebook and validation design go to text-classification, and the full methods checklist to methods-reporting.
argument-hint: '[draft | audit] [target journal, publisher, or funder] [path to the manuscript and project]'
allowed-tools:
- Read
- Glob
- Grep
- Bash
- Write
- Edit
- WebFetch
- AskUserQuestion
---

# LLM Use Disclosure

Journals now ask two different questions about language models, and authors tend to answer one and miss the other. Did a model help write or prepare the manuscript? Did a model produce or process the evidence? The first is a disclosure with a placement rule. The second is a methods obligation, and what a replicator needs goes well beyond what any journal form requests. This skill produces both from an inventory of what the project actually did.

**Related skills.** `text-classification` and `llm-calibration-logprobs` design and validate a model-based measure; this skill reports one. `methods-reporting` holds the wider reporting checklist. `data-management-plan` covers what may be sent to a hosted model in the first place. `replication-package` archives the prompts and outputs this skill lists.

## Ground rules

- **Report what happened, from evidence.** Build the inventory from scripts, logs, configuration files, and the author's account, not from what a statement usually says. An item the author cannot document is written as undocumented, with what would recover it.
- **Fetch the policy; do not recall it.** Policies in this area change within months, and several have reversed earlier positions. Read the target outlet's current page, record its URL and the date or version shown, and quote the sentence that sets each requirement. Publisher sites often refuse automated requests. A dated archive copy counts if you label it as one; a search-engine summary does not, and is recorded only as a lead. If no copy can be read, mark the placement NOT CHECKED, name the page the author must read, and still draft the statement with the full item set from Step 3 so that only its placement stays open.
- **The author signs the statement.** Draft it in the author's voice for the author to verify. Every policy read for this skill holds the human authors responsible for the content, and none lets a model be an author.
- **Mark what you do not know.** A draft written before the author has answered carries a placeholder for each gap, `[UNDOCUMENTED: model version]`, and each placeholder is listed in the open items. A statement with a placeholder in it is not ready to submit; say so.
- **Never understate.** If a use falls between "assistive" and "generative," disclose it. The cost of an unneeded sentence is small; AJPS treats non-disclosure as grounds for declining a manuscript.

## Step 1 — Inventory every use

Settle the scope first: which manuscript version is being submitted, and whether any step of the method lives in another repository. Then search before asking. Look for API clients and model identifiers in code, prompt files, model output caches, notebooks, and session exports. Coding assistants leave different traces: commit trailers and co-author lines, assistant instruction files, handoff and session notes, and review reports saved in the project. These show that an assistant was used and on what, and seldom which model; record the model as undocumented unless a log names it. Then ask the author once about uses that leave no trace in the repository: chat sessions, editing tools, translation, literature search, image generation, and tools co-authors used.

In scope are generative models and large pretrained models driven by prompts, including vision-language models used for OCR. A topic model, a tokenizer, or a conventional OCR engine is an ordinary method and is reported as one.

One row per use:

| Field | Content |
|---|---|
| Task | What the model did, in one line |
| Kind | `writing` (language, editing, translating the manuscript, summarizing sources, drafting a cover letter or submission form), `review` (feedback on a draft, a pre-submission review, an AI-text detector or a rewrite guided by one), `code` (generating, restructuring, or checking analysis code), `method` (coding, classification, extraction, OCR, synthetic data, simulation, translating data for a human coder, any step whose output enters the evidence), `search` (finding or screening literature), `image` |
| Tool and model | Product, provider, exact model identifier, version or snapshot |
| Access | API, web interface, or local weights; for local, the source and revision |
| Dates | First and last use |
| Inputs | What was sent, and whether it included personal, confidential, or unpublished material. An assistant that read data files in the project received them |
| Human check | Who verified the output, how, and on how much of it |
| Where it lands | The sections, tables, figures, or code files that depend on it |

## Step 2 — Read the target's policy

Fetch the journal's author instructions and its publisher's AI policy; a journal's own text overrides its publisher's. For a proposal, fetch the funder's. Extract four things: what must be disclosed, where, which items the statement must contain, and what is prohibited.

Policies agree on little beyond disclosure itself, so check these points each time:

- **Threshold.** Some outlets exempt basic language and grammar checking; others require disclosure of any use. Restructuring or rewriting is exempt at some and disclosable at others.
- **Placement.** A writing disclosure goes in the acknowledgments, a dedicated declaration, a footnote, or the methods section, depending on the outlet. Several also want it in the cover letter or a submission questionnaire, and the manuscript text must match the questionnaire.
- **Code.** Some outlets exempt code refinement. Political science journals that verify replication materials tend to require disclosure of generated or checked code.
- **Figures.** Captions usually carry the disclosure for a generated image, and several publishers bar generated or altered images that present research results.
- **Literature search.** Required at some outlets and not at others.
- **Method-specific limits.** At least one large publisher lists synthetic participants and model-led qualitative analysis as inappropriate uses, while others permit model coding with validation. Check before the design depends on it.

Funders differ more widely than journals: one requires disclosure of tools and how they were used in the proposal, one asks only that a model used as a source appear in the reference list, one merely encourages a statement, and one will not consider an application substantially developed by AI as the applicant's original work. Read the call's own text.

## Step 3 — Write the statement

If the manuscript already has a statement, compare it with the inventory before drafting and report what it omits or contradicts.

One statement, covering every `writing`, `review`, `code`, `search`, and `image` row, placed where the policy says. It names each tool with its version, says what it was used for and on which parts, says how the authors checked the result, and ends with the authors taking responsibility for the content. Where the outlet asks for dates, the access route, or the sections affected, give them. Keep it factual; do not characterize the use as minor. Where assistants worked on the analysis code and the repository does not record who wrote which lines, say that assistants were used on the code and name the scripts or stages involved; do not apportion authorship of lines you cannot attribute. A sentence about what the authors did themselves is the author's to write, so leave it as a marked prompt.

Uses of kind `method` do not belong in this statement alone. They go in the methods section, and the statement points there.

## Step 4 — Write the methods text and the appendix

Journal forms ask for a tool name and a purpose. A replicator needs the following, which is the core of the GUIDE-LLM checklist (Feuerriegel et al. 2026) and the replication literature it draws on. For each `method` row:

1. **Purpose and role.** What the model did, and whether a human reviewed each output or the step ran unattended.
2. **Model.** Name, provider, size where known, exact identifier, the date or dates of access, and a link to the model card or weights.
3. **Access.** API, web interface, or local; batch or interactive; for local runs, the quantization and serving software.
4. **Parameters.** Temperature, maximum tokens, seed, number of runs, reasoning or thinking setting. State them even when they are the defaults (Törnberg 2024).
5. **Prompts.** The exact system and user prompts, any few-shot examples, and the output schema, in full in the appendix or the archive.
6. **State.** Whether items were processed independently or a session carried context between them, and any fine-tuning.
7. **Data sent.** What left the researchers' machines, whether it was personal or sensitive, and under what terms.
8. **Validation.** The human-coded benchmark, how it was drawn, who coded it, the agreement or accuracy statistics, and how model error is carried into the estimates. If there is no human benchmark, write that there is none; agreement between two models is not validation. If the codebook or prompt was revised after seeing model outputs, say so and on which data.
9. **Post-processing.** Parsing, repairs, exclusions, and how refusals and malformed outputs were counted.
10. **Stability.** Whether the step was rerun, over what interval, and the variation observed. For a hosted model that may change or be withdrawn, say so, and say what was archived so the result survives the model (Barrie, Palmer and Spirling).
11. **Model choice.** Why this model, and for a closed model, why an open one would not serve. No journal policy read for this skill requires this; the methods literature does, and referees ask.
12. **Code and outputs.** Where the scripts, prompts, and raw model outputs are archived.

Archive the raw outputs. Reported numbers that rest on a hosted model can be recomputed from saved outputs after the model is gone, and cannot be regenerated otherwise.

## Audit mode

Given a manuscript with an existing statement, build the inventory as in Step 1 and compare. Report, in this order: uses the statement omits; `method` uses disclosed only in the acknowledgments; items the target's policy requires that are absent, with the policy sentence quoted; appendix items from Step 4 that are missing; and claims in the statement the project's files contradict, such as a model version that does not match the code.

## Output

Four new files beside the manuscript, in the manuscript's own format (`.tex` for a LaTeX paper, otherwise Markdown): `llm-use-inventory`, `ai-use-statement`, `llm-methods-appendix`, and `llm-use-open-items`. The open items list every placeholder, every NOT CHECKED placement, any use the target outlet restricts, and any point where the manuscript's text and the project's files disagree, each with who resolves it. Do not edit the manuscript unless asked.

## Sources

ICMJE *Recommendations* II.A.4. COPE Council, *Authorship and AI tools* (2023; v1 2024). Author instructions and AI policies of Cambridge University Press (APSR, Political Analysis), AJPS (11 August 2026), Springer Nature, Science, Elsevier (June 2026), Sage, Wiley, Taylor and Francis, Oxford University Press, and APA Journals, read November 2026. Feuerriegel et al. (2026), GUIDE-LLM. Barrie, Palmer and Spirling, *Replication for Language Models*. Törnberg (2024). Spirling (2023). European Commission, *Living Guidelines on the Responsible Use of Generative AI in Research* (4th version, 2026). Funder positions: NWO, Horizon Europe application form v5.1, ERC Scientific Council (2023), NSF (2023), NIH NOT-OD-25-132. Full entries are in `SOURCES.md`.
