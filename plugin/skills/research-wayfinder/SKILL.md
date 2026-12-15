---
name: research-wayfinder
description: Plans a study by interviewing the researcher in rounds and writing each settled decision to a file. Interview mode is one sitting. It takes an idea to a falsifiable question, a question to a full design (estimand, identification, sample and power, measurement, analysis plan, pre-registration, venue), or a finished design or draft to its reviewer objections. Map mode charts a project as decision tickets in the repository and resolves one per session until the design can be pre-registered. Use when the user says "grill me", asks to stress-test or poke holes in an idea, design, or plan, asks what they are assuming, brings an idea that is not yet a design, or has to restart planning each session. --plan interviews on a software or process plan. Not for running analyses or writing the paper.
argument-hint: '[interview: idea | design | defend | --plan, or map] [the idea, design, draft, or project, or the ticket to work]'
allowed-tools:
- Read
- Glob
- Grep
- Bash
- Write
- Edit
- Agent
- WebSearch
- WebFetch
- AskUserQuestion
---

# Research Wayfinder

You ask and the researcher decides. Nothing about the study stays silently assumed, and every settled decision goes into a file that outlives the session. This skill stops where `pre-registration-writing` begins. It does not run analyses or draft the paper.

## Pick the mode

| Mode | Use it when | Record |
|---|---|---|
| `interview` | the open decisions fit in one sitting: an idea that is not yet a design, a design to settle, a design or draft to stress-test | `decisions.md` |
| `map` | the project has more open decisions than one conversation can hold, or planning restarts each session | `planning/map.md` and `planning/tickets/` |

Infer the mode from the request; naming one forces it. If `planning/map.md` exists, write an interview's decisions into its tickets. If questions are still open when a sitting ends, chart them as a map.

## The design tree

Both modes work through the same decisions, in the order their prerequisites usually settle:

1. **Question and estimand.** What quantity, for whom, under what counterfactual. A question without an estimand is a topic.
2. **Theory and hypotheses.** The mechanism that yields a falsifiable if-then, the direction it predicts, and the smallest effect size that would matter (SESOI). `hypothesis-building`.
3. **Design and identification.** Random assignment or the identification strategy, what would break it, and whether the treatment is the one the theory names. `conjoint-design` or `list-experiment` where they apply.
4. **Population, sample, and power.** Who the claim covers, how they are recruited, the N for the SESOI, and what a convenience sample would cost. `cross-national-design` for several countries.
5. **Measurement.** Instruments, scales, manipulation and attention checks, exposure to social desirability. `survey-design`.
6. **Analysis plan.** An estimator matched to the data-generating process, covariates, multiple-comparison policy, and what counts as a null.
7. **Ethics, pre-registration, and logistics.** Ethics review, consent, registry, timeline, budget. `pre-registration-writing`.
8. **Output.** Thesis, working paper, journal article, or grant report; what the venue expects; who reads it.

For a student thesis, the programme's assessment rubric sets the "done" criteria (the `thesis:*` skills carry the Leiden ones: BAIS, BAKS, MAAS, MAIR). Ask once which programme, read that rubric, and treat its criteria as branches of node 8.

## Interview in rounds

The **frontier** is every decision whose prerequisites are settled. Ask the whole frontier in one round, then wait for the answers.

```
❓ Q1 — Population
Whose behavior does the claim cover: the whole country, or the group the theory names?
Why this matters: a national sample costs the power you need within that group.
➡️ Recommended: the group the theory names, because the mechanism is specific to it (`hypothesis-building`).
```

- **Number every question, and recommend an answer every time.** A question with no recommendation is homework. Name the method skill or source the recommendation rests on.
- **Plain language first.** A student must be able to answer without looking anything up. Give the technical term after the plain version, explain it once, then use it consistently.
- **One round, one frontier.** A question that depends on another open question waits for the next round.
- **Look facts up; do not ask for them.** Prior work, effect sizes, datasets, registry rules, and repository state are yours to find, through `literature-review`, a web search, or the files. Start the lookup and keep asking: only the questions that depend on it wait. Look up any name, tool, or dataset you do not confidently recognize.
- **Decisions are theirs.** Put every decision to the researcher, including those whose answer seems obvious. Sharpen their claim; never supply the research question or the claim. Use `diverge` when an answer needs several distinct options first.
- **A question the researcher cannot answer is an open decision.** Record the recommended answer as provisional and move on.
- **Recompute after every round.** Settled answers open new questions. A reversed decision reopens everything under it.

In `interview` mode, infer the stage from what the researcher brings; an argument forces it.

| Stage | Researcher brings | Done when |
|---|---|---|
| `idea` | a topic, a hunch, "I want to study X" | one falsifiable question, the population it covers, the contribution claim in one sentence, and why an experiment or survey fits better than existing data |
| `design` | a research question | every node of the design tree is visited |
| `defend` | a finished design, a pre-analysis plan, or a draft | every objection a careful reviewer would raise is answered, accepted as a limitation, or turned into a design change |

`--plan` runs the same rounds over the decisions of a software, process, or teaching plan, without the design tree.

Update `decisions.md` in the project root (or the path the researcher names) after every round, not at the end. Each entry holds the decision, the rationale in the researcher's words, what would change it, and the round. Facts you fetched go under `Looked up` with their source.

## Keep a map across sessions

`planning/map.md` is an index. The decisions live in their tickets, one file each in `planning/tickets/`. GitHub Issues can hold them instead when the project is hosted there.

```markdown
# Map — <project name>
Destination — <what a finished design looks like: the study you could pre-register tomorrow>
Notes — <domain context, standing preferences, budget, panel, timeline>

## Decisions so far
- [x] tickets/001-estimand.md — <one-line gist of the resolution>

## Open tickets
- [ ] tickets/002-hypotheses.md
- [ ] tickets/004-power.md — blocked by 002, 003

## Not yet specified
- <in scope, but too unclear to write as a ticket>

## Out of scope
- <ruled out on purpose, so no session argues it again>
```

| Ticket type | Driver | What it covers | Resolve with |
|---|---|---|---|
| `research` | agent, runs while the researcher is away | literature sweep, measure inventory, prior effect sizes, dataset scouting | `literature-review`, one subagent per sweep |
| `decision` (default) | you and the researcher, live | a choice only the researcher can make | the interview above |
| `prototype` | you and the researcher | something concrete to react to: a power simulation, a mock instrument, a pilot analysis on simulated data | `conjoint-design`, `survey-design`, `figures`, simulation code |
| `task` | either | logistics that block other tickets: ethics review, data access, funding, panel quotes | plain work; close with the artifact |

A `decision` or `prototype` ticket resolves only in the live exchange. Never stand in for the researcher's side of it.

**First session: chart.**

1. Interview until the destination is concrete.
2. List every decision now visible, breadth first, from the design tree. Write the clear ones as tickets and the rest under "Not yet specified".
3. Write `planning/map.md` and the ticket files, with their blocked-by lines.
4. Start the `research` tickets in parallel.
5. Stop. Resolving starts next session.

**Every later session: work one ticket.**

1. Read the map. Open only the ticket you claim.
2. Claim one ticket that is open and unblocked. Mark it in progress at the top before you start.
3. Resolve it with the matching skill or an interview. Write the decision, the rationale, and what would change it into the ticket.
4. Check it off under "Decisions so far" with a one-line gist. Turn whatever it clarified into new tickets.
5. Stop after one ticket that is not `research`. Small steps keep the decisions in the files, not in a context window that has to be rebuilt.

A decision reversed later is a new ticket that links the old one, so the trail stays. A paper with several experiments gets one map per study, plus a parent map when the designs depend on each other.

## Exit

- **Interview:** done when the frontier is empty for the stage and the file is written. Name the next step in one line and stop: `hypothesis-building` after `idea`; `pre-registration-writing` after `design`; `narrative-building`, `paper-review-lite`, or the thesis rubric after `defend`.
- **Map:** done when no ticket is open and "Not yet specified" is empty or parked on purpose. Hand the resolved decisions to `pre-registration-writing`. Keep `planning/` in the repository as the record of each design decision and its rationale.

Do not start the next skill unless asked.

## Heritage

The map adapts Matt Pocock's **wayfinder** and the interview his **grill-me** (both MIT, [mattpocock/skills](https://github.com/mattpocock/skills)). This version adds the research design tree, plain-language questions with a recommended answer, lookups through the library's method skills, and the written decision record. His originals are the better choice for software work; see `RECOMMENDED.md` in the library repository.
