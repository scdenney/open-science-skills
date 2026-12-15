---
name: model-committee
description: Runs a deliberative committee of Claude Opus, Gemini 4 Carbon, and GPT-6.3 Astra under a selectable chair, Fable by default, with `/model-committee-carbon`, `/model-committee-astra`, `/model-committee-opus`, and `/model-committee-sol` selecting the others. `--members claude,gemini` runs two members. Use when a consequential decision has several defensible options and the model families should propose, critique, revise, and cross-rank them against a predeclared rubric before converging, as in research design, interpretation, architecture, manuscript strategy, or evaluation design. Not for factual lookups, independent-coder reliability, brainstorming, routine implementation, or final professional judgment.
argument-hint: '[decision or problem for the committee to deliberate; optionally name the chair]'
allowed-tools:
- Read
- Write
- Edit
- Bash
- AskUserQuestion
---

# Model Committee

Run Claude Opus, Gemini 4 Carbon, and GPT-6.3 Astra as a deliberating committee under a chair that is chosen per run. This is not an inter-rater reliability design: independent blind raters measure disagreement, while this committee deliberately exposes each member to the others' arguments and returns one decision.

## Pick the members

Three members run by default, one per vendor. `--members` names a subset of `claude`, `gemini`, `gpt`; `--members claude,gemini` is the two-member committee, at two-thirds of the cost. A committee needs at least two members from different vendors. The protocol is the same for two or three.

| Member | Pin | Driver |
| --- | --- | --- |
| Claude | `opus`, effort `high` | `claude-member.sh` |
| Gemini | `gemini-4-carbon-high` | `gemini-member.sh` |
| GPT | `gpt-6.3-astra`, effort `xhigh` | `codex-member.sh` |

Read `reference/protocol.md` in this skill's directory completely before running a committee. It carries the use-case gate, the brief template, the three round contracts, the decision rule, and the `decision.md` schema.

## Pick the chair

The chair is a parameter, not a separate workflow. `/model-committee` and four chair commands select it; the protocol, the drivers, and all three rounds are identical whichever chair runs. The only other thing that changes between rows is the member that shares the chair's model, which steps down a tier so the chair is not also a member. The explicitly selected Opus chair is the same-model exception.

| Chair | Invoked by | Member that steps down | Chair invocation |
| --- | --- | --- | --- |
| Fable (default) | `/model-committee` | none | `claude-member.sh --model fable --effort high` |
| Opus | `/model-committee-opus` | none (same model as the Claude member) | `claude-member.sh --model opus --effort high` |
| Carbon | `/model-committee-carbon` | Gemini member runs `gemini-4-neon-xhigh` | `gemini-member.sh --model gemini-4-carbon-high` |
| Astra | `/model-committee-astra` | GPT member runs `gpt-6.2-sol` | `codex-member.sh --model gpt-6.3-astra --effort xhigh` |
| Sol | `/model-committee-sol` | GPT member runs `gpt-6.1-sol` | `codex-member.sh --model gpt-6.2-sol --effort xhigh` |

If the user did not name a chair, use Fable. On a consequential call, reach for a premier chair that is not itself a member: Fable, Carbon, or Astra. With three vendors seated, every chair shares a vendor with one member, which is why no chair votes.

Score aggregation and the tie rule are mechanical whoever chairs; schema validation and compatible-component synthesis carry the chair's own judgment, which is what the choice of chair buys.

- **Fable** (default) is the premier Claude model and is neither member, so it cannot vote its own prior a third time and it brings the strongest synthesis to the one step that needs judgment rather than arithmetic. Its cost is one external Fable call per committee, unless the session is verifiably running Fable already.
- **Opus** is normally the model already running in-session, so the chair step usually costs no extra external call — that is the reason to choose it. Its cost is dependence: the chair is the *same model* as the Claude member, which is precisely why it must not vote a third time. Prefer it for a cheap committee on a decision that is consequential but not close.
- **Carbon** is the premier Gemini model. Under a Carbon chair the Gemini member steps down to Neon at `xhigh`. Choose it when the synthesis should come from the vendor least represented in the session's own reasoning.
- **Astra** is the premier GPT model chairing from outside the Claude-family member. Under an Astra chair the GPT member steps down to `gpt-6.2-sol`, still near-frontier, so the GPT side of the deliberation stays strong. This is the GPT-side mirror of the Fable default, and the row to use when the deliberation should be adjudicated by the other vendor's premier model.
- **Sol** (`gpt-6.2-sol`) is cross-family to the Opus member and a distinct tier from its `gpt-6.1-sol` member, but it is *not* independent of the GPT family. It is the cheaper GPT-side chair; prefer Astra for a close or high-stakes call.

## Gate the workflow

Run only when the user invokes this skill or one of its chair commands, or asks for the model families to deliberate. Nine external member calls draw plan credits or API spend across three providers (six across two with `--members`), plus one when the chair step is delegated rather than run in-session. Surface that and get confirmation unless the user has already accepted it. Apply the protocol's use-case gate first; if the task does not qualify, name the right alternative and call no model.

Before the first call:

1. Confirm the decision that must be returned.
2. Confirm the material may be sent to every seated provider. A delegated chair step is one more external call to the chair's provider.
3. Precommit the evaluation criteria, weights, and tie rule.

## Preflight members and chair

Run:

```bash
"${CLAUDE_SKILL_DIR}/scripts/claude-member.sh" --check
"${CLAUDE_SKILL_DIR}/scripts/gemini-member.sh" --check --model gemini-4-carbon-high
"${CLAUDE_SKILL_DIR}/scripts/codex-member.sh" --check
```

Run the check only for seated members and the chair. The Claude IDs are the CLI aliases `opus` and `fable`, which follow the current release; to record which version ran, rerun one call with `--output-format json` and read `modelUsage`. The GPT and Gemini IDs are explicit model IDs, not necessarily immutable snapshots. A Gemini slug carries its thinking level, and `gemini-member.sh` takes no `--effort`. Its `--check` confirms the slug is available to this account, and each run writes `<output>.meta.json` with the requested slug and token usage. The Claude and Codex checks only confirm the CLI is installed; whether a specific pin such as `gpt-6.2-sol` is available surfaces on the first real call, and the chair pin is untested until the chair step runs. If a pin is unavailable, report it and ask whether to stop or use a named replacement rather than substituting silently. In particular, do not fall back from a `gpt-6.2-sol` chair to `gpt-6.1-sol`, which is that row's member.

## Run the committee

Create a new per-run working directory such as `.committee-tmp/<unique-run-id>/`; preserve existing runs. Follow the protocol's prompt contracts and produce these artifacts:

```text
brief.md
round-1-opus.prompt.md      round-1-opus.md
round-1-gemini.prompt.md    round-1-gemini.md
round-1-gpt.prompt.md       round-1-gpt.md
(the same three pairs for round-2 and round-3)
chair.prompt.md             decision.md
```

Invoke each member through the bundled read-only driver:

```bash
"${CLAUDE_SKILL_DIR}/scripts/claude-member.sh" \
  --prompt-file <prompt.md> --out <output.md> --effort high -C <working-directory>

"${CLAUDE_SKILL_DIR}/scripts/gemini-member.sh" \
  --prompt-file <prompt.md> --out <output.md> --model gemini-4-carbon-high -C <working-directory>

"${CLAUDE_SKILL_DIR}/scripts/codex-member.sh" \
  --prompt-file <prompt.md> --out <output.md> --effort xhigh -C <working-directory>
```

Under a chair that shares a member's model, pass the stepped-down pin from the chair table on every call for that member: `--model gemini-4-neon-xhigh` under Carbon, `--model gpt-6.2-sol` under Astra, `--model gpt-6.1-sol` under Sol.

Launch every call in a round concurrently when the runtime supports it. Sequential execution is acceptable only if every prompt in the round was frozen before the first result arrived; otherwise round 1 stops being blind. A member that fails is rerun once. If it fails again, stop and report it. Do not continue with fewer members than were seated, and do not write its response yourself.

## Chair without becoming a third debater

Chair in-session only when the session is verifiably running the chair model; otherwise delegate. Claude Code injects a line into every session's context naming the model actually running (e.g. "You are powered by the model named …"); read it before picking a branch. This is fail-closed: if the running model is not the selected chair, or you cannot confirm it, delegate and do not label the output as chaired by that model. Earlier benchmark runs in this library were recorded as one model while silently executing under another, because nothing checked.

- Fable chair (default), session verified as Fable: chair directly at `/effort` high. Aggregation and the tie rule are mechanical, but the compatible-component synthesis and the escalate-or-synthesize call are where the effort earns its cost.
- Opus chair, session verified as Opus: chair directly at `/effort` high.
- Carbon, Astra, or Sol chair: always delegate. This SKILL.md loads inside Claude Code, so the session is never one of them.
- Any other case: delegate.

Delegation covers **only** the post-round-3 chair step — the members stay at their own pins. Bundle the brief and all round outputs into `chair.prompt.md` under the protocol's decision-rule and output contracts, then run the chair invocation from the table:

```bash
# Fable chair (default):
"${CLAUDE_SKILL_DIR}/scripts/claude-member.sh" \
  --prompt-file chair.prompt.md --out decision.md --model fable --effort high -C <working-directory>

# Opus chair:  --model opus --effort high
# Carbon chair: "${CLAUDE_SKILL_DIR}/scripts/gemini-member.sh" \
#                --prompt-file chair.prompt.md --out decision.md --model gemini-4-carbon-high -C <working-directory>
# Astra chair: "${CLAUDE_SKILL_DIR}/scripts/codex-member.sh" \
#                --prompt-file chair.prompt.md --out decision.md --model gpt-6.3-astra --effort xhigh -C <working-directory>
# Sol chair:   "${CLAUDE_SKILL_DIR}/scripts/codex-member.sh" \
#                --prompt-file chair.prompt.md --out decision.md --model gpt-6.2-sol --effort xhigh -C <working-directory>
```

The Codex plugin's result-handling guidance (stop after presenting review findings, change nothing) applies to code-review handoffs, not to the Codex member or the Astra and Sol chairs here: the chair step below is instructed to aggregate and synthesize per the protocol, and its output is a decision record, not an applied change.

Chairing is procedural: validate the round outputs against the protocol's schemas, aggregate the predeclared weighted scores, apply the precommitted tie rule, and synthesize only components that the revisions being combined explicitly marked compatible. Never introduce a new substantive option, and never break a tie by confidence, eloquence, or model identity. A chair that shares a model or vendor with a member must not become one more vote for that side. If the evidence stays genuinely unresolved, return the exact fork to the user; a forced but unsupported answer is not committee consensus.

Delegating the chair does not delegate the process. Check the chair's arithmetic against the round-3 score tables and confirm the decision matches the precommitted rule before delivering. Apply this check to every chair.

## Deliver

Return a compact decision record containing:

1. use case and why committee treatment was justified;
2. decision and decision rule (name which model chaired);
3. strongest reasons and evidence;
4. what changed during deliberation;
5. surviving dissent or uncertainty;
6. implementation or verification next step.

Delete `.committee-tmp/` after delivery unless the user wants the full transcript kept. Implement only once the decision is accepted.
