---
name: data-management-plan
description: Drafts or audits a research data management plan and the personal-data section of a proposal, for NWO, ERC and Horizon Europe, or an institutional template built on the Science Europe core requirements. Covers data description, documentation, storage and security, GDPR handling of survey and text data including special-category data and text sent to hosted model APIs, retention, sharing, repository and license, and costs. Use when writing the data management section of a grant proposal, the full plan due after an award, or the data paragraph of an ethics application, or when checking an existing plan before it goes to a data steward. The publication archive itself goes to replication-package.
argument-hint: '[draft | audit] [funder: nwo | erc | horizon | institutional] [path to the proposal, design, or existing plan]'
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

# Data Management Plan

A data management plan (DMP) is read by a data steward and a funder, not by referees, and both read it against a template. This skill fills the right template from what the project will actually do, and marks every answer that only the researcher, the data steward, or the privacy officer can give.

**Related skills.** `replication-package` builds and audits the archive a plan promises. `pre-registration-writing` fixes the design the plan describes. `survey-design` and `qualtrics-ops` decide what personal data a survey collects. `llm-use-disclosure` reports model use in the manuscript; this skill covers what happens to the data sent to a model.

## Ground rules

- **Fetch the current template before drafting.** Templates and deadlines change, and a plan written to last year's form is returned. Find the funder's research data management page and the template it links, then the institution's rules, which usually come in layers: a university regulation, a faculty protocol, and sometimes an institute's own. Search for them; do not guess a URL. Record each document's version and date in the header, or the file name and the day you read it where it carries none. Templates and regulations are mostly Word and PDF files, as are a project's plan, consent form, and ethics application; convert them with `pandoc` or `pdftotext`, or with `doc-to-markdown`. If a document cannot be reached or read, say so and mark the affected answers NOT CHECKED.
- **Draft, do not decide.** The lawful basis for processing, whether a data protection impact assessment (DPIA) is needed, and whether a transfer outside the EEA is permitted are decisions for the institution's privacy officer. Write the facts those decisions rest on, propose an answer, and label it PROPOSED, FOR PRIVACY OFFICER.
- **Describe what will happen.** A plan is a commitment the funder can hold the project to. Do not promise open data the consent form does not permit, a repository the institution does not support, or a retention period the storage cannot meet. Where the design is not settled, write the open decision, not a guess.
- **One answer per question.** Stewards score each question as sufficiently or insufficiently addressed. "Data will be stored securely" is insufficient; a named system, who has access, and the backup schedule is sufficient.

## Step 1 — Establish the facts

Read the proposal, design, or pre-registration, then ask once for what is missing:

1. Funder and stage: proposal section, full plan after award, a project in the field, or a finished project preparing its deposit.
2. Institution and faculty, and whether a data steward has been consulted. NWO requires the consultation and asks for the date.
3. Each dataset: collected or re-used, type and format, expected size, and whether it contains personal data.
4. Who handles the data outside the institution: survey platform, panel vendor, transcription or OCR service, cluster, hosted model API, code host, cloud sync, AI coding assistant, co-authors abroad.
5. What participants were or will be told about sharing and reuse, in the consent text.
6. The intended repository, and any reason the data cannot be public.

## Step 2 — Pick the template

| Funder | What is due | When | Structure |
|---|---|---|---|
| NWO | A four-question data management section in the proposal, then a full plan | The section with the proposal. The full plan is submitted and approved before the project starts | Data lifecycle: re-use, types, documentation, storage, personal data, preservation and sharing, resources |
| ERC | A plan as a deliverable | Six months after the project starts, then kept current | FAIR: findable, accessible, interoperable, re-usable, plus resources and security. Ethics is outside the ERC template |
| Horizon Europe | A plan as a deliverable | As the grant agreement sets, then updated | FAIR, plus other outputs, resources, security, ethics |
| Institutional | The institution's template | Before data collection | Usually the Science Europe core requirements |

Not every instrument asks for the proposal section, so read the call. Where NWO asks for it, the section is advisory to the committee and does not enter the funding decision, so keep it short and consistent with the budget. NWO accepts an institutional template that meets the Science Europe core requirements. Horizon Europe grants require data in a trusted repository under CC BY, CC0, or equivalent, with metadata under CC0, and any exception justified in the plan.

## Step 3 — Answer the sixteen questions

These cover NWO, ERC, Horizon Europe, and the Science Europe core requirements at once. Draft all sixteen, then map them onto the chosen template. A question the template has no place for goes under the nearest heading, or in a short closing section, with a note that the template does not ask it; do not drop it.

1. Administrative details: project, plan version and date, data steward consulted and when.
2. Existing data re-used: source, terms of use, provenance.
3. New data: collection methods, types, formats, volume.
4. Documentation and metadata: codebook, README, and a named standard such as DDI.
5. Quality control: validation at entry, checks on cleaning, how errors are logged.
6. Storage, backup, and recovery during the project, and who has access.
7. Security for sensitive data, every transfer outside the institution, and each processor.
8. Personal data: categories, proposed lawful basis, special-category exception, consent, DPIA, de-identification.
9. Ownership and intellectual property, including vendor and co-author terms.
10. Ethics review and applicable codes of conduct.
11. Selection for preservation and the retention period.
12. What is shared, what is restricted and why, and when, including any embargo.
13. Repository, persistent identifier, license, and whether metadata are open.
14. Software and other outputs: code, prompts, model versions, instruments.
15. The person responsible for the plan and for the data after the project.
16. Costs and how they are covered.

Quality control is asked by Science Europe, ERC, and Horizon Europe and is absent from NWO's template. Ethics is asked by Science Europe and Horizon Europe and excluded from ERC's. Write both anyway; the institution's review will ask.

## Step 4 — Personal data

Survey and text data in political science are rarely anonymous at collection, and the plan has to say so plainly.

- **Political opinions are special-category data** under GDPR Article 9. A survey on immigration attitudes, vote choice, or party identification collects them even with no name attached, as long as a respondent can be singled out through a panel ID, IP address, timestamp, or free text.
- **Pseudonymized data are still personal data.** A dataset with panel IDs replaced by study IDs is pseudonymized while anyone holds the key, the vendor included. Call it anonymous only when re-identification is not reasonably possible, and say what was removed to get there: IDs, timestamps finer than the day, small-cell demographics, free text.
- **Open-text answers identify people.** Respondents name employers, towns, and relatives. State whether free text is shared, redacted, or held back, and who reads it for redaction.
- **Large-scale processing of special categories is a DPIA trigger** under Article 35. Many institutions run a short pre-screening form before a full DPIA; find out whether one was filed and what it concluded. Describe the scale and categories and route the question to the privacy officer; do not conclude either way.
- **Every outside handler is a processor or a recipient.** For each one list what data it receives, where it is hosted, the agreement in place, and when it deletes its copy. Panel vendors and survey platforms belong here.
- **Hosted model APIs are a transfer.** Sending respondent text to a commercial model sends personal data to a third party, often outside the EEA. The European Commission's guidelines on generative AI in research say not to give third parties' personal data to external systems without the data subject's consent, and institutions may restrict which tools are allowed. State which data go to which model, under what terms on retention and training use, and whether a local or institution-hosted model is used for anything identifiable. If respondent text went to an external API without consent covering it, write that down as an issue for the privacy officer. An AI coding assistant working in a directory that holds respondent files can read them and send them to its provider, so it belongs in the same list as a model called on purpose.

## Step 5 — Retention and sharing

- Use the retention period of the stricter authority. NWO and Leiden University set a minimum of ten years; the Netherlands Code of Conduct for Research Integrity sets a period "appropriate for the discipline." Other institutions differ, so read the local regulation.
- "As open as possible, as closed as necessary" needs a reason for each restriction: consent wording, re-identification risk, a vendor's license, third-party copyright in a corpus. "Sensitive" is not a reason.
- Name a trusted repository that issues persistent identifiers, and the license. Restricted deposit with access on request is a legitimate answer for data that cannot be public; "available from the author" is not.
- Data that underpin a publication are due at publication. Say what is deposited then and what waits for the end of the project.
- Scanned archival material and scraped text carry their own rights. Record the holder's terms for each corpus and whether derived text can be shared when the images cannot.

## Audit mode

For an existing plan, score each of the sixteen questions as addressed, insufficiently addressed, missing, or contradicted, and quote the sentence that answers it. Contradicted means the plan answers the question and the project's own files show otherwise; it is the most serious score and the one a reading of the plan alone cannot give.

Then check the plan against two things.

- **The other documents.** The consent text permits the sharing the plan promises, the budget contains the costs the plan names, the ethics application lists the same processors and the same answer on personal data, and the pre-registration describes the same data. Where an approved consent form and the fielded one differ, the fielded text is what participants agreed to and the difference is itself a finding. Compare costs with the application budget, and with actual spending if the project has started.
- **What the project did.** For a project in the field or finished, compare the plan with the survey platform's settings and export fields, the vendors actually used, the sample and countries actually fielded, where the files sit, and what the repository contains. A plan that says no identifiers are collected while the export carries IP addresses or panel IDs is contradicted.

Report contradictions and inconsistencies first; they are what gets a plan returned, and after an award they are compliance problems. Do not quote personal data, contract terms, or budget figures in the report beyond what the finding needs.

## Output

In draft mode, a plan in the chosen template's order, with a header giving the template version, the sources read and their dates, and a list of every PROPOSED and NOT CHECKED item with the person who resolves it. In audit mode, a report with the same header, the contradictions and inconsistencies, the sixteen-question table with its evidence, the files the audit rests on and those it could not read, and the open questions with who resolves each. Write to a new file; do not overwrite an existing plan.

## Sources

NWO, *Research data management* and DMP template (2020; Zenodo v2, 2023). ERC Scientific Council, *Open Research Data and Data Management Plans* v4.1 (2022). European Commission, Horizon Europe DMP template v1.1 (2022) and Model Grant Agreement Annex 5. Science Europe, *Practical Guide to the International Alignment of Research Data Management*, Extended Edition (2021). Leiden University, *Research Data Management Regulations* (2021). *Netherlands Code of Conduct for Research Integrity* (2018). GDPR Articles 9, 35, 89. European Commission, *Living Guidelines on the Responsible Use of Generative AI in Research* (2026). Wilkinson et al. (2016). Full entries are in `SOURCES.md`.
