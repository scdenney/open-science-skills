#!/usr/bin/env bash
# claude-peer.sh — invoke Claude Code (Anthropic) as a read-only cross-vendor peer for orchestrate.
#
# Runs a separate Claude CLI consult using a self-contained prompt.
# The caller may pair it with an OpenAI worker for a blind cross-vendor review.
# Different vendors can still share errors; compare their checkable evidence.
# Parent sandbox, authentication, and network permissions apply.
#
# Usage:
#   claude-peer.sh [-C DIR] [--timeout SEC] [--model ID] [--effort LEVEL]
#                  [--out FILE] (--prompt TEXT | --prompt-file PATH | -)
#
#   -C DIR          working dir Claude sees (default: $PWD)
#   --timeout SEC   hard kill after SEC seconds (default: 600); exit 124
#   --model ID      default: fable; select a different Claude model explicitly
#   --effort LEVEL  reasoning effort, passed to claude as --effort LEVEL
#                   (default: high)
#   --out FILE      also save the answer here once the run succeeds; refused if
#                   FILE already has content
#   --prompt TEXT   prompt as a single argument
#   --prompt-file P read prompt from file P
#   -               read prompt from stdin
set -euo pipefail

DIR="$PWD"; TIMEOUT=600; MODEL="fable"; EFFORT="high"; OUT=""; PROMPT=""; PROMPT_SET=0

die(){ echo "claude-peer: $*" >&2; exit 2; }

while [ $# -gt 0 ]; do
  case "$1" in
    -C|--dir)      DIR="${2:?}"; shift 2 ;;
    --timeout)     TIMEOUT="${2:?}"; shift 2 ;;
    --model)       MODEL="${2:?}"; shift 2 ;;
    --effort)      EFFORT="${2:?}"; shift 2 ;;
    --out)         OUT="${2:?}"; shift 2 ;;
    --prompt)      PROMPT="${2:?}"; PROMPT_SET=1; shift 2 ;;
    --prompt-file) PROMPT="$(cat "${2:?}")"; PROMPT_SET=1; shift 2 ;;
    -)             PROMPT="$(cat)"; PROMPT_SET=1; shift ;;
    -h|--help)     grep '^#' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *)             die "unknown argument: $1" ;;
  esac
done

[ "$PROMPT_SET" -eq 1 ] || die "no prompt — pass --prompt, --prompt-file, or -"
[ -n "$PROMPT" ] || die "empty prompt rejected"

command -v claude >/dev/null 2>&1 || die "claude CLI not found on PATH"
[ ! -s "$OUT" ] || die "output already exists: $OUT"

# Python is already required by the library; enforce the deadline on macOS and
# Linux alike (GNU `timeout` is not preinstalled on macOS).
run_with_timeout() {
  python3 -c '
import os, signal, subprocess, sys
seconds = int(sys.argv[1])
process = subprocess.Popen(sys.argv[2:], stdin=subprocess.DEVNULL, start_new_session=True)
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
' "$@"
}

command -v python3 >/dev/null 2>&1 || die "python3 is required to enforce --timeout"

run() {
  cd "$DIR" || exit 2
  # Read-only consult: plan mode blocks edits, safe mode skips the caller's
  # hooks and plugins, and the session is not saved. The prompt goes after "--"
  # so that a brief starting with a dash is not read as an option. The caller's
  # output style is inherited even in safe mode, so reset it.
  local cmd=(claude --safe-mode -p --model "$MODEL" --permission-mode plan
             --output-format text --no-session-persistence
             --settings '{"outputStyle":"default"}')
  if [ -n "$EFFORT" ]; then cmd+=(--effort "$EFFORT"); fi
  run_with_timeout "$TIMEOUT" "${cmd[@]}" -- "$PROMPT"
}

if [ -n "$OUT" ]; then
  # Publish only a complete answer. A failed run leaves no file, so a retry can
  # use the same path.
  mkdir -p "$(dirname "$OUT")"
  RESULT="$(mktemp "${TMPDIR:-/tmp}/claude-peer.XXXXXX")"
  trap 'rm -f "$RESULT"' EXIT
  CODE=0
  (run) > "$RESULT" || CODE=$?
  if [ "$CODE" -ne 0 ]; then
    cat "$RESULT" >&2
    echo "claude-peer: Claude exited $CODE (124 is a timeout); $OUT was not written" >&2
    exit "$CODE"
  fi
  [ -s "$RESULT" ] || die "Claude returned no output"
  cat "$RESULT" > "$OUT"
  cat "$RESULT"
else
  run
fi
