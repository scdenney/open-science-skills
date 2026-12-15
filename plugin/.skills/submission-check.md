---
name: submission-check
description: Checks a manuscript package against the target journal's current author rules before upload, and again when the editorial office sends it back. Reads the live author pages and records each requirement as a dated quotation, measures the files (words, abstract, and pages on the journal's own basis, anonymity in the text, properties, links, and hidden content), compares the title, abstract, and counts across the manuscript, title page, letter, and form answers, and assembles the upload set with an item type and audience for each file. Never submits. Use when preparing, packaging, or checking a submission to a named journal, moving a rejected paper to the next one, or answering a return for formatting or missing items. Content review goes to paper-review-lite, typesetting to paper-tex, and replies to referees to referee-response.
argument-hint: '[target journal] [path to the manuscript or package] [optionally the letter from the editorial office]'
allowed-tools:
- Read
- Glob
- Grep
- Bash
- Write
- Edit
- WebFetch
- WebSearch
- AskUserQuestion
---

# Journal Submission Check

An editorial office checks a submission against its own list before an editor reads the paper. What it sends back often has nothing to do with the argument: a statement in the wrong section, a missing template, a link where the journal wanted a file, a form answer that does not match the manuscript. All of these can be found in advance by reading the rules closely and measuring the files that will be uploaded. This skill does both. The authors do the submitting.

**Related skills.** This skill checks the package, not the argument. `paper-review-lite` reviews the content and `paper-tex` does the typesetting. Several items on a journal's list have a skill of their own: `citation-check` for the references, `figure-table-audit` for the exhibits, `llm-use-disclosure` for the AI statement, `methods-reporting` for reporting standards, and `replication-package` for the data statement and deposit. Use a report one of them has already written if it covers this version of the paper, and name the ones that have not run on it.

## Ground rules

- **Quote the rule.** Do not state a journal's rule from memory or in paraphrase. Rules change within months, and a paraphrase drops the condition that matters. Record the journal's own sentence, its URL, and the date you read it.
- **Check the files that will be uploaded, after the last edit.** A result belongs to one build. After any later change, a co-author's included, run the script again and reread what changed.
- **Use four verdicts.** `PASS`, also for a rule that does not apply, with the reason. `FAIL`. `ASK`, for what only the authors know. `NOT CHECKED`, with the reason, for a rule you could not read or a measurement you could not make. The package is ready when every row is a `PASS`.
- **Leave the authors' acts to the authors.** Do not enter a password, press the final approval, or answer a declaration for someone, such as a conflict of interest or a co-author's personal details. Nothing goes into the system that the authors have not read.
- **Do not reword an official document.** A registration, an ethics letter, or a license goes in as issued. Black out what identifies the authors, say so on the page, and change nothing else. A box drawn over text leaves the text in the file, so take it out and run the script on the result.

## Step 1 — Settle what is being submitted

Establish from the request and the project: whether you are to prepare the package or only to check it, in which case you change nothing in it; the journal and article type; whether this is a first submission, a revision, or a package the office returned; whether reviewers see the authors' names; which files are built from which source, and with what command; and which journals had the paper before. If the project has its own packaging script, run it and use the steps below for what it leaves out.

Then check for a reason to wait or go elsewhere. Journals pause for weeks around holidays, and the notice may be only on the home page or the login page. Some cap submissions per author and count co-authored ones, so every author has to be asked. If this journal has declined the paper before, find out whether it will look at it again.

## Step 2 — Read the journal's rules

Journals spread their rules over several pages. Read how to prepare the manuscript, how to submit it, each policy those pages link to (AI use, preregistration, data, human subjects, anonymity), the publisher's policy where the journal defers to it, and every template or checklist they name. Save the text of each, without the HTML, in `submission/<journal>/rules-<date>/`, because a page can change after you submit. Five things go wrong here:

- **The page was cut off.** Author pages are long, and a fetch tool may return only the beginning. A summary made from it will say "not stated" about a rule further down. Check that the saved text reaches the last heading.
- **The page was searched, not read.** A search finds only the words you thought of. On 15 December 2026 JEPS announced a "winter hiatus" on its home page. A search for "closed" or "pause" does not find it. Never record that a rule or notice is absent because a search came back empty.
- **The site refuses automated readers.** Ask the author to open the page and paste or save it. A search engine's extract is only a lead, and a row that rests on one stays `NOT CHECKED`.
- **Two pages disagree.** Quote both, follow the one revised more recently, and tell the author. On 15 December 2026, AJPS allowed 25 pages of supporting information on one page and 20 on another.
- **The rule is one line in a list, or inside a template.** JEPS asks for its own reporting table for preregistered studies in a single sentence. A table of your own with the same content does not meet it. The template then requires a fixed sentence in the main text, which the author pages do not mention. Read the instructions in a template as rules.

Write `submission/<journal>/SUBMISSION.md` with one row per requirement, also when you are only checking. If the file exists, add a dated section, and check again what the older ones call met.

| Requirement | The journal's words | Page and date read | Where the package meets it | Verdict |
|---|---|---|---|---|

Give a rule with a condition its own row. Cambridge's journals, for example, want the caption of a figure to say so if AI tools made or modified the figure. When the files do not show whether the condition holds, the verdict is `ASK`.

Never carry a package over from another journal unchecked. On the same date, four political science journals wanted a preregistration in four ways: AJPS as an anonymized file of its own, APSR in the online appendix or behind an anonymized link, POQ as an anonymized link in the main text, and JEPS as a document open to reviewers plus the table above. AJPS rules out placeholders such as "AUTHOR CITATION" in most cases and APSR says not to redact self-citations, where other journals expect masking. Word limits differ in the same way: APSR counts tables and figures, and POQ leaves them out.

## Step 3 — Measure the files

List the files in `submission/<journal>/submission.json`, with paths relative to that folder:

```json
{
  "title": "The title exactly as it should print",
  "identity": ["Surname", "Name of the University", "maildomain.edu", "username", "grant 123.456"],
  "allowed": ["Surname (and Coauthor )?\\(2021\\)"],
  "must_not_name": ["Journal That Had It Before"],
  "files": [
    {"path": "upload/0_title_page.pdf", "role": "title_page", "seen_by": "editors"},
    {"path": "upload/1_manuscript.pdf", "role": "manuscript", "seen_by": "reviewers",
     "max_words": 10000, "counts": ["text", "notes", "captions"], "max_abstract_words": 150},
    {"path": "upload/2_appendix.pdf", "role": "appendix", "seen_by": "reviewers", "max_pages": 25, "pages_not_counted": 1},
    {"path": "answers.md", "role": "answers", "seen_by": "nobody"}
  ]
}
```

Run `python3 "${CLAUDE_SKILL_DIR}/scripts/check_submission.py" submission/<journal>/submission.json`. There is no need to read its source. It reads PDF, Word, text, and zip files and changes nothing. PDFs need poppler. `role` is `manuscript`, `appendix`, `title_page`, `letter`, `answers`, `registration`, `source`, `count`, or `other`. `seen_by` is `reviewers`, `editors`, or `nobody`. The script stops at a name it does not know, because a misspelled one would switch a check off.

- **`identity`** holds every string that could name an author: surnames, names in their original script, institutions in each language, mail domains, user names, grant and ethics numbers, registry and repository IDs. For a surname that is also an ordinary word, give the full name. Clear a legitimate third-person citation with a pattern in `allowed`, and leave the name on the list.
- **`counts`** lists the parts the journal counts, from `text`, `notes`, `captions`, `tables`, `abstract`, `references`, `front` (what stands before the abstract), and `appendix` (one in the same file). A Word file gives an exact count. A PDF gives an upper bound, which settles the matter when it is under the limit. When it is over, do not subtract an estimate. Build a scratch copy without the parts the journal leaves out (graphics in draft mode, table bodies emptied), list it with the role `count`, `seen_by` `nobody`, and the word limit, and run again. Do not count the LaTeX source: `texcount` and `detex` miss the words that citation commands print. If the project has a counter of its own, compare what it leaves out with the journal's rule.
- **Two more keys.** `author_property` is what the journal wants in the author field of the manuscript file, such as "Anonymous". `"anonymous_review": false` turns the anonymity checks off.

The script reports `PASS`, `FAIL`, `REVIEW`, and `NOT CHECKED`, and exits non-zero on a `FAIL` or `NOT CHECKED`. Open each `REVIEW` item in the file and decide it. Copy the file hashes it prints into `SUBMISSION.md`, so that the record shows which build was checked.

## Step 4 — Read what a script cannot judge

- **Placement.** For each statement (AI use, funding, conflicts, ethics, data, preregistration), compare where it is with where the journal wants it, and who can see that place. The right statement in the wrong section is a `FAIL`.
- **Agreement with the form.** Some statements must match the submission questionnaire, as the AI statement must at AJPS. Keep the wording of record in one file and copy it from there.
- **Pointers.** Whatever the text says reviewers can open has to be in the package under that name, or behind a link that opens for someone signed out and names nobody. The public address of an embargoed OSF registration opens for no one outside the project. A view-only link does open. Its anonymous form hides the contributors, and not a name or a university written in the registration or its files. A completed checklist or reporting table points to pages too. Open each one, because the text may have moved or never been written.
- **Pictures.** Look at each page the script lists as holding images. Survey screenshots, consent forms, and approval letters carry logos and names that no text search finds.
- **References and exhibits.** Rerun `citation-check` if the reference list changed. APSR desk-rejects a paper that cites a work it cannot find and will not take it again. Rerun `figure-table-audit` if anything moved, because a late edit renumbers exhibits.

## Step 5 — Assemble the upload set

Build into `upload/`, with numbered file names that identify nobody. In `SUBMISSION.md`, give each file its item type as the site names it and who can open it. The type decides who sees the file. At AJPS a file uploaded as "other" never reaches the referees. That is wrong for an appendix and right for an ethics letter that names the university.

Draft `answers.md` with what the form will ask: title, abstract, keywords, word count, classifications, funding and grant numbers, ethics approval, data statement, related papers, and opposed reviewers. Mark as `ASK` what only the authors know. List the file in `submission.json` under the role `answers`, so that a stale abstract or word count is caught.

## Step 6 — At the submission site

The author logs in. If asked, fill in fields and attach files, and stop before the final approval. Compare the site's file list with the record, file by file. Then read the PDF the site builds from beginning to end: the order, missing files, figures, fonts, and names on pages that reviewers will see. After the author submits, record the manuscript number, the date, and the answers given.

## When the office sends it back

1. Save the letter in `submission/<journal>/`. Give each point a row: the office's words, the rule behind it or "not on the journal's pages", every place in the package where the same problem occurs, and the fix.
2. Fix the problem everywhere. The office lists the pages where it noticed it.
3. Follow the office where it and the published page differ, and add its instruction to the requirements table.
4. Check the returned submission as if it were new. Attached files can be missing, and form fields still hold the old counts.
5. Repeat Steps 3 and 4 in full. A fix changes lengths and page numbers.

## Report

Say first whether the package is ready. Then list every `FAIL`, `ASK`, and `NOT CHECKED` row with the one thing that would close it, followed by the number of rows that passed, the pages you could not read, and where the upload set is.
