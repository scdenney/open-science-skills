---
name: advisor
description: Consult an independent, read-only Gemini 4 Carbon advisor before committing to a substantive interpretation, approach, or final result. Not for routine work, implementation, or file edits. The calling Antigravity session, usually on Hydrogen or Neon, holds the task and escalates one decision point.
---

# Advisor (Gemini 4 Carbon)

This is the Antigravity advisor maintained in this library. It is a single-turn, independent, read-only consult. It is not delegated implementation and not a substitute for the lead's judgment.

Use a new output path for each run; the driver refuses to overwrite an existing file.

## Choose the model

The advisor is Gemini 4 Carbon. Carbon offers `low`, `medium`, and `high`; the slug carries the level. Tell the user the slug and the reason in one line.

| Slug | Use for |
|---|---|
| `gemini-4-carbon-high` (default) | an interpretation or design decision, stuck or non-converging work, a change of approach, a completion check |
| `gemini-4-carbon-medium` | a bounded question with a checkable answer, a sanity read before writing |

A session already running Carbon gets a separate review context from this skill, not an independent model family. For a decision that needs a second family, use the cross-vendor peers in `orchestrate` or the `model-committee` skill.

Hydrogen is not an advisor tier. It suits tightly specified mechanical work with objective acceptance checks, not judgment or synthesis.

## When to consult

- Before committing to a substantive interpretation, writing or analysis strategy, or change of approach.
- When stuck: repeated errors, a non-converging approach, or results that do not fit.
- Before declaring a multi-step task complete, after the deliverable is durable.
- Before high-impact decisions that are hard to verify cheaply.

Do not consult for simple orientation or routine, cheaply verifiable work. On longer work, use one focused consultation before committing to the approach and one before final sign-off when the residual risk warrants it.

## Run a consult

1. Write a self-contained briefing: task, key evidence and paths, current approach or claim, alternatives considered, exact question, and any irreversible or high-impact consequences. The advisor has no access to this conversation.
2. Make any deliverable durable before a completion review.
3. Resolve `SKILL_DIR` as the directory containing this `SKILL.md`, then run:

   ```bash
   "$SKILL_DIR/scripts/agy-peer.sh" --check --model gemini-4-carbon-high
   "$SKILL_DIR/scripts/agy-peer.sh" --prompt-file <briefing-path> --out <output-path> -C "$PWD" --model gemini-4-carbon-high
   ```

4. Read the output, verify factual claims where possible, and record why you follow or decline any material recommendation.

The driver runs `agy -p` in plan mode, which blocks file edits, and writes `<output-path>.meta.json` with the requested slug, the `agy` version, and token usage. The `agy` envelope does not report which model ran; an unknown slug fails instead of falling back. If the nested call cannot start (sandbox, network, or sign-in), report the missing consult and continue the authorized work without claiming it was reviewed.

## Decision rules

- Ask one decision-focused question per consult; do not turn the advisor into an unbounded co-worker.
- Treat advice as evidence, not authority. Primary evidence and direct checks outrank confidence or rhetoric.
- If the advisor identifies an unresolved material conflict, run one focused follow-up consult instead of broadening the first prompt.
- If the advisor's recommendation conflicts with authoritative evidence, state the conflict and follow the evidence.
- If high-impact uncertainty remains after a consult, stop and ask the human.
