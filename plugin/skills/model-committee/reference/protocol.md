# Model Committee Protocol

## Contents

1. Use-case gate
2. Committee brief
3. Round 1: blind proposals
4. Round 2: cross-critique and revision
5. Round 3: blinded cross-ranking
6. Decision rule
7. Output contract

## 1. Use-case gate

Choose the instrument before calling a model.

| Task shape | Route |
|---|---|
| A fact, calculation, or behavior can be settled by an authoritative source, proof, test, or experiment | Verify directly with one agent |
| Disagreement itself is the measurement and must remain interpretable | Independent, blind members whose judgments are scored for agreement (e.g., Krippendorff's alpha) without deliberation, not this committee |
| The goal is several creative approaches for user selection | `/diverge` or `/diverge --codex` |
| The specification is fixed and work is primarily execution | One suitable implementation agent |
| One consequential choice is required among defensible alternatives, with shared evidence and an explicit rubric | Model committee |
| Legal, medical, financial, safety-critical, or similarly high-stakes judgment | Committee may advise, but a qualified human decides |

A task qualifies only when all four required conditions hold:

1. **Decision:** one recommendation or plan must be returned.
2. **Contestability:** at least two defensible positions exist before seeing model outputs.
3. **Common evidence:** every member can receive materially the same evidence and constraints.
4. **Evaluability:** criteria can be declared before proposals are read.

Then require at least one value condition:

- different model-family priors are likely to expose a blind spot;
- the decision is costly enough to justify nine member calls (six with two members); or
- the user explicitly wants deliberation as an audit trail.

Good use cases:

- architecture, API, data-model, or migration choices with real tradeoffs;
- research design, estimand, identification, robustness, or interpretation decisions;
- manuscript framing, contribution positioning, reviewer-response strategy, or revision planning;
- ambiguous root-cause diagnosis after obvious tests are exhausted;
- prompt, model, evaluation, or agent-workflow design;
- standards, governance, or policy recommendations with documented constraints;
- reconciling two already-developed plans into one executable strategy.

Poor use cases:

- lookups, summaries, translation, formatting, or deterministic transformations;
- mass classification where agreement is a reliability statistic;
- unconstrained brainstorming where no immediate decision is needed;
- tasks too underspecified to define a rubric;
- sensitive inputs that cannot be sent to every seated provider;
- urgent, low-value work where latency and cost exceed the expected benefit.

## 2. Committee brief

Freeze `brief.md` before round 1. Include:

```markdown
# Committee brief

## Decision required
One sentence naming the decision—not merely the topic.

## Use case
Category and why committee treatment is justified.

## Shared evidence
Facts, file paths, source excerpts, test output, and explicit uncertainties.

## Constraints
Hard requirements, exclusions, time/cost limits, and reversibility.

## Evaluation rubric
| Criterion | Weight | What success means | Disqualifier |
|---|---:|---|---|

## Tie rule
Human adjudication / compatible synthesis / weighted-score winner.

## Required output
Exact granularity and format of the final decision.
```

Weights must total 100. Use equal weights only when there is no principled reason to differ. A hard constraint is a disqualifier, not a low score.

Default tie rule:

1. a candidate every member ranks first wins;
2. otherwise choose the highest aggregate weighted rubric score if its margin over the runner-up exceeds 5% of the maximum possible score;
3. within 5%, synthesize only if the revisions being combined each identify the components as compatible;
4. otherwise ask the human.

For high-stakes decisions, replace steps 2–4 with human adjudication.

Write the tie rule out in full in the brief. Members and a delegated chair never see this protocol, so "the default tie rule" tells them nothing.

## 3. Round 1: blind proposals

The committee seats two or three members, one per vendor; the rounds are the same for either size. Create every member's prompt file before launching any call. Give every member the identical brief and this contract:

```text
You are one member of a multi-model committee. Work independently. You have not
seen any other member's answer. Propose one decision that best satisfies the
brief; do not list several unranked options.

Return:
1. DECISION — one sentence.
2. REASONING — criterion-by-criterion argument grounded in shared evidence.
3. TRADEOFFS — what this choice gives up.
4. FAILURE TEST — evidence that would make the choice wrong.
5. CONFIDENCE LIMITS — unresolved facts, without a numeric confidence score.

Do not infer absent evidence. Do not appeal to model identity or authority.
```

Reject and rerun malformed responses once. Do not repair substantive reasoning as chair.

## 4. Round 2: cross-critique and revision

Give each member the common brief, every round-1 proposal, and the same contract. Label proposals `Proposal A`, `Proposal B`, and with three members `Proposal C`; do not emphasize authorship.

```text
Deliberate after reading every initial proposal.

Return:
1. STEELMAN PEERS — strongest version of each proposal that is not yours.
2. CRITIQUES — for each proposal, yours included, its strongest
   evidence-based weakness, under a heading naming the proposal.
3. REVISED DECISION — one complete candidate decision.
4. CHANGES — what you changed after reading the peers and why.
5. COMPATIBILITY — elements of the proposals that can be combined without
   violating the brief, naming the proposals each comes from; write NONE if
   no principled hybrid exists.
6. RESIDUAL DISAGREEMENT — the remaining factual or value dispute.

Concede valid points. Do not preserve your initial position merely for consistency.
```

The revised decision, not the initial proposal, advances to ranking.

## 5. Round 3: blinded cross-ranking

Extract the revised decisions into anonymous `Candidate A`, `Candidate B`, and with three members `Candidate C`. Rotate their order across member prompts to reduce order effects: reversed for two members, and `A B C`, `B C A`, `C A B` for three. Record the mapping. Include the brief and rubric.

```text
Score every candidate independently against the predeclared rubric.

For every criterion, assign each candidate an integer score from 0 to 5 and cite
the specific evidence or requirement supporting that score. A hard-constraint
violation is DISQUALIFIED regardless of total score.

Return:
1. SCORE TABLE — criterion, weight, one score column per candidate, evidence.
2. DISQUALIFIERS — candidate and violated constraint, or NONE.
3. WEIGHTED TOTALS — for each candidate, the sum over criteria of
   weight × score ÷ 5, on a 0 to 100 scale.
4. FORCED RANK — a complete order of all candidates, such as B>A>C; no ties.
5. BEST OBJECTION TO YOUR RANK — one sentence.

Judge the candidates, not their presumed authors. Do not use confidence,
eloquence, length, or model identity as a criterion.
```

Normalize candidate labels before aggregation, using the recorded mapping, because each prompt orders them differently. Recompute every weighted total from the score table; a member that reports totals on another scale is corrected from its own scores, not rerun.

## 6. Decision rule

Apply in order:

1. Drop any candidate with a verified hard-constraint violation.
2. If every ranking puts the same candidate first, select it.
3. If first places split, compute each reviewer's weighted total for each candidate, then sum reviewer totals.
4. If the leader's aggregate margin over the runner-up exceeds the precommitted threshold, select the leader. A two-to-one split of first places is not by itself a decision; the scores decide.
5. Otherwise create a hybrid only from elements that the round-2 revisions being combined each marked compatible, and rescore it against hard constraints.
6. If no qualified winner remains, ask the human to resolve the documented fork.

Do not add bonus points for agreement. Do not average away a disqualifier. Do not let the chair add a vote for the member whose model family it shares.

## 7. Output contract

Write `decision.md`:

```markdown
# Committee decision

## Use case and eligibility
## Decision
## Rule applied
## Rubric result
## Why this won
## Changes produced by deliberation
## Dissent and uncertainty
## Failure test
## Next action
```

The final answer must not claim consensus when the rule selected a split-vote winner. Use precise labels: `unanimous`, `weighted-score decision`, `compatible synthesis`, or `human-adjudicated`.
