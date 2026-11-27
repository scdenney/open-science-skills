#!/usr/bin/env bash
# Read-only Gemini consult through the Antigravity CLI (agy -p, plan mode).
# One implementation, copied byte-identically wherever a skill needs it
# (agy-peer.sh, gemini-member.sh); check.sh fails if the copies differ.
set -euo pipefail

ME="$(basename "$0")"
MODEL="gemini-4-carbon-high"
WORKDIR="$PWD"
PROMPT=""
PROMPT_FILE=""
OUT=""
TIMEOUT_SECONDS=900
CHECK=0

usage() {
  printf '%s\n' \
    "Usage: $ME [-C DIR] [--model SLUG] [--timeout SEC] [--out FILE] (--prompt TEXT | --prompt-file FILE | -)" \
    "       $ME --check [--model SLUG]" \
    '' \
    'Runs one read-only turn (agy --mode plan) and prints the final response, or' \
    'writes it to --out, which must not exist. With --out, FILE.meta.json records' \
    'the requested model slug, the agy version, and token usage. The slug carries' \
    'the effort (gemini-4-carbon-high, gemini-4-neon-xhigh); see agy models.'
}

die() { printf '%s: %s\n' "$ME" "$*" >&2; exit 2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check) CHECK=1; shift ;;
    --prompt) PROMPT="${2:-}"; shift 2 ;;
    --prompt-file) PROMPT_FILE="${2:-}"; shift 2 ;;
    -) PROMPT_FILE="/dev/stdin"; shift ;;
    --out) OUT="${2:-}"; shift 2 ;;
    -C) WORKDIR="${2:-}"; shift 2 ;;
    --model) MODEL="${2:-}"; shift 2 ;;
    --timeout) TIMEOUT_SECONDS="${2:-}"; shift 2 ;;
    # Accepted so callers can pass the same flags to every vendor's driver.
    --mode) case "${2:-}" in consult|cross-check) shift 2 ;; *) die "read-only driver; unsupported --mode: ${2:-}" ;; esac ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown argument: $1" ;;
  esac
done

command -v agy >/dev/null || die 'agy CLI not found'
[[ "$MODEL" =~ ^[a-z0-9.-]+$ ]] || die "bad --model: $MODEL"

if [[ "$CHECK" -eq 1 ]]; then
  agy --version
  # Free call: lists the slugs this account can select. No model turn runs.
  agy models 2>/dev/null | cut -f1 | grep -Fxq "$MODEL" || die "model not available to this account: $MODEL"
  printf 'model available: %s\n' "$MODEL"
  exit 0
fi

command -v python3 >/dev/null || die 'python3 is required to enforce --timeout'
[[ "$TIMEOUT_SECONDS" =~ ^[1-9][0-9]*$ ]] || die '--timeout must be a positive integer'
[[ -d "$WORKDIR" ]] || die "working directory not found: $WORKDIR"
[[ -n "$PROMPT" || -n "$PROMPT_FILE" ]] || die 'one of --prompt, --prompt-file, or - is required'
[[ -z "$PROMPT" || -z "$PROMPT_FILE" ]] || die 'give only one prompt source'
if [[ -n "$OUT" ]]; then
  case "$OUT" in /*) ;; *) OUT="$PWD/$OUT" ;; esac
  [[ ! -e "$OUT" && ! -L "$OUT" ]] || die "output already exists: $OUT"
  [[ ! -e "$OUT.meta.json" ]] || die "output already exists: $OUT.meta.json"
  mkdir -p "$(dirname "$OUT")"
fi
WORKDIR="$(cd "$WORKDIR" && pwd -P)"

# agy -p does not read a prompt from stdin, and one argv string is capped near
# 128 KB on Linux. The prompt goes in a file the model is told to read.
STAGE="$(mktemp -d "${TMPDIR:-/tmp}/agy-peer.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT
if [[ -n "$PROMPT_FILE" ]]; then
  [[ "$PROMPT_FILE" == /dev/stdin || -r "$PROMPT_FILE" ]] || die "unreadable --prompt-file: $PROMPT_FILE"
  cat "$PROMPT_FILE" > "$STAGE/prompt.md"
else
  printf '%s\n' "$PROMPT" > "$STAGE/prompt.md"
fi
[[ -s "$STAGE/prompt.md" ]] || die 'prompt is empty'

INSTRUCTION="This is a read-only consultation. Read the file $STAGE/prompt.md completely and follow its instructions. Do not create or edit any file and do not write an implementation plan. Return your complete answer as the text of your final response."

# Plan mode is the read-only guard: without it a headless run edits files.
# It is applied as a slash command, so --disable-slash-commands would remove it.
cd "$WORKDIR"
set +e
python3 - "$TIMEOUT_SECONDS" "$STAGE/envelope.json" \
  agy -p "$INSTRUCTION" --model "$MODEL" --mode plan --sandbox --add-dir "$STAGE" \
  --output-format json --print-timeout "${TIMEOUT_SECONDS}s" <<'PY'
import os, signal, subprocess, sys
seconds = int(sys.argv[1]) + 30  # agy enforces --print-timeout; this is the backstop
with open(sys.argv[2], 'wb') as out:
    process = subprocess.Popen(sys.argv[3:], stdin=subprocess.DEVNULL, stdout=out, start_new_session=True)
    try:
        code = process.wait(timeout=seconds)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGTERM)
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            pass
        try:
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        process.wait()
        sys.exit(124)
sys.exit(code if code >= 0 else 128 - code)
PY
CODE=$?
set -e
[[ "$CODE" -ne 124 ]] || { printf '%s: timed out after %ss\n' "$ME" "$TIMEOUT_SECONDS" >&2; exit 124; }
[[ "$CODE" -eq 0 ]] || { printf '%s: agy exited %s\n' "$ME" "$CODE" >&2; exit "$CODE"; }

# Fail closed: a run that produced no usable answer is an error, never an empty result.
python3 - "$STAGE/envelope.json" "$STAGE/answer.md" "$STAGE/meta.json" "$MODEL" "$(agy --version 2>/dev/null | head -n 1)" <<'PY' || die 'no usable response (see message above)'
import json, sys
envelope_path, answer_path, meta_path, model, version = sys.argv[1:6]
try:
    envelope = json.load(open(envelope_path))
except ValueError as exc:
    sys.exit(f'agy printed no JSON envelope: {exc}')
status = envelope.get('status')
response = (envelope.get('response') or '').strip()
if status != 'SUCCESS':
    sys.exit(f"agy status {status}: {envelope.get('error', 'no error text')}")
if not response:
    sys.exit('agy returned an empty response')
if 'implementation_plan.md' in response and len(response) < 600:
    sys.exit('agy wrote a plan file instead of answering; restate the prompt as a question')
open(answer_path, 'w').write(response + '\n')
meta = {
    'requested_model': model,
    'agy_version': version,
    'mode': 'plan',
    'conversation_id': envelope.get('conversation_id'),
    'duration_seconds': envelope.get('duration_seconds'),
    'num_turns': envelope.get('num_turns'),
    'usage': envelope.get('usage'),
    'note': 'The agy envelope does not report the model that ran; an unknown slug fails instead of falling back.',
}
json.dump(meta, open(meta_path, 'w'), indent=2)
PY

if [[ -n "$OUT" ]]; then
  # link(2) fails if another run has claimed OUT, preserving that run's result.
  python3 -c 'import os, shutil, sys
try:
    os.link(sys.argv[1], sys.argv[2])
except OSError:
    # Cross-device: copy without replacing an existing file.
    with open(sys.argv[2], "xb") as dst, open(sys.argv[1], "rb") as src:
        shutil.copyfileobj(src, dst)' "$STAGE/answer.md" "$OUT" || die "cannot publish output without replacing an existing file: $OUT"
  cp "$STAGE/meta.json" "$OUT.meta.json"
else
  cat "$STAGE/answer.md"
fi
