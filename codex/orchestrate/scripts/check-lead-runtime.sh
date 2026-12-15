#!/usr/bin/env bash
# Verify the model and reasoning effort actually running the current Codex turn.
set -euo pipefail

CODEX_STATE_ROOT="${CODEX_HOME:-$HOME/.codex}"
THREAD_ID="${CODEX_THREAD_ID:-}"

die() {
  printf 'orchestrate preflight: %s\n' "$*" >&2
  exit 2
}

[[ -n "$THREAD_ID" ]] || die 'cannot verify the active runtime because CODEX_THREAD_ID is unset; stop and report this instead of assuming the lead model'
[[ -d "$CODEX_STATE_ROOT/sessions" ]] || die "cannot verify the active runtime because the Codex sessions directory is unavailable: $CODEX_STATE_ROOT/sessions"

shopt -s nullglob
session_files=("$CODEX_STATE_ROOT"/sessions/*/*/*/*"$THREAD_ID".jsonl)
shopt -u nullglob

[[ ${#session_files[@]} -eq 1 ]] || die "expected exactly one rollout for current thread $THREAD_ID, found ${#session_files[@]}; stop rather than guessing"

python3 - "${session_files[0]}" <<'PY'
import json
import re
import sys

# The oldest generation of each tier that may lead. This is a minimum, not a list
# of IDs, so a session on a new release is not refused until this file is edited.
MINIMUM = {"astra": (6,), "sol": (6, 1)}
session_path = sys.argv[1]
latest = None
reroute = None

try:
    with open(session_path, encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, 1):
            try:
                event = json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(
                    f"orchestrate preflight: invalid JSON in current rollout at line {line_number}: {exc}"
                )
            if event.get("type") == "turn_context":
                latest = event.get("payload") or {}
                reroute = None
            elif (
                event.get("type") == "model_reroute"
                or (
                    event.get("type") == "event_msg"
                    and (event.get("payload") or {}).get("type") == "model_reroute"
                )
            ):
                reroute = event.get("payload") or event
except OSError as exc:
    raise SystemExit(f"orchestrate preflight: cannot read current rollout: {exc}")

if latest is None:
    raise SystemExit(
        "orchestrate preflight: current rollout has no turn_context; stop rather than guessing"
    )

if reroute is not None:
    raise SystemExit(
        "orchestrate preflight: Codex recorded a model reroute for the current turn; "
        f"details={json.dumps(reroute, sort_keys=True)}. Do not proceed as if Astra were the lead."
    )

model = latest.get("model")
effort = latest.get("effort")
if not model or not effort:
    raise SystemExit(
        "orchestrate preflight: current turn_context does not expose both model and effort; "
        "stop rather than guessing"
    )

match = re.fullmatch(r"gpt-(\d+(?:\.\d+)*)-(astra|sol)", model)
if not match or tuple(map(int, match[1].split("."))) < MINIMUM[match[2]]:
    raise SystemExit(
        "orchestrate preflight mismatch: "
        f"current runtime is {model} at {effort}; supported leads are Astra from GPT-6 on "
        "and Sol from GPT-6.1 on. Do not proceed. Ask the operator to select "
        "Astra or Sol in /model while keeping the selected reasoning effort, verify with /status, "
        "and invoke $orchestrate again."
    )

mode = f"{match[2].capitalize()}-lead"
print(f"orchestrate preflight OK: {model} at {effort} ({mode} mode)")
PY
