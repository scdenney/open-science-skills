# Model Committee (Carbon-chaired)

Run the `model-committee` skill with the **Gemini 4 Carbon chair**. Two things change from the default, not one: Carbon chairs instead of Fable, and the Gemini member steps down one tier from Carbon to `gemini-4-neon-xhigh` so the chair is not also a member. Members are therefore Claude Opus, Gemini 4 Neon, and GPT-6.2 Astra; Carbon validates schemas, aggregates the weighted scores, applies the precommitted tie rule, and runs the compatible-component synthesis. Always delegate that step via `gemini-member.sh --model gemini-4-carbon-high`, since this skill loads inside Claude Code and the session is never Carbon.

Use this row when the synthesis should come from the vendor least represented in the session's own reasoning, or when a Fable session wants the committee chaired from outside its own family.

Follow the skill's chair table and protocol as written. Use this for consequential, ambiguous choices that require one answer; route factual verification, independent-coder reliability, open-ended ideation, and routine implementation to the simpler matching workflow.

$ARGUMENTS
