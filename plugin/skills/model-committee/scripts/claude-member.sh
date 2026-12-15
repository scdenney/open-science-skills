#!/usr/bin/env bash
set -euo pipefail

MODEL="opus"
WORKDIR="$PWD"
PROMPT_FILE=""
OUT=""
EFFORT=""
TIMEOUT_SECONDS=900

usage() {
  printf '%s\n' \
    'Usage: claude-member.sh --prompt-file FILE --out FILE [-C DIR] [--model ID] [--effort LEVEL] [--timeout SEC]' \
    '       claude-member.sh --check'
}

die() { printf 'claude-member: %s\n' "$*" >&2; exit 2; }

if [[ "${1:-}" == "--check" ]]; then
  command -v claude >/dev/null || die 'Claude Code CLI not found'
  claude --version
  exit 0
fi

while [[ $# -gt 0 ]]; do
  case "$1" in
    --prompt-file) PROMPT_FILE="${2:-}"; shift 2 ;;
    --out) OUT="${2:-}"; shift 2 ;;
    -C) WORKDIR="${2:-}"; shift 2 ;;
    --model) MODEL="${2:-}"; shift 2 ;;
    --effort) EFFORT="${2:-}"; shift 2 ;;
    --timeout) TIMEOUT_SECONDS="${2:-}"; shift 2 ;;
    -h|--help) usage; exit 0 ;;
    *) die "unknown argument: $1" ;;
  esac
done

command -v claude >/dev/null || die 'Claude Code CLI not found'
[[ -n "$PROMPT_FILE" && -r "$PROMPT_FILE" ]] || die 'readable --prompt-file is required'
[[ -n "$OUT" ]] || die '--out is required'
[[ -d "$WORKDIR" ]] || die "working directory not found: $WORKDIR"
[[ "$TIMEOUT_SECONDS" =~ ^[1-9][0-9]*$ ]] || die '--timeout must be a positive integer'
if [[ -n "$EFFORT" ]]; then
  case "$EFFORT" in low|medium|high|xhigh|max) ;; *) die "bad --effort: $EFFORT (low|medium|high|xhigh|max)" ;; esac
fi
case "$PROMPT_FILE" in /*) ;; *) PROMPT_FILE="$PWD/$PROMPT_FILE" ;; esac
case "$OUT" in /*) ;; *) OUT="$PWD/$OUT" ;; esac
[[ ! -s "$OUT" ]] || die "output already exists: $OUT"
WORKDIR="$(cd "$WORKDIR" && pwd -P)"
mkdir -p "$(dirname "$OUT")"

# The caller's output style is inherited even in safe mode. Reset it: its extra
# blocks would identify the Claude member in the blinded rounds.
cmd=(claude --safe-mode -p --model "$MODEL" --permission-mode plan --output-format text --no-session-persistence
     --settings '{"outputStyle":"default"}')
[[ -n "$EFFORT" ]] && cmd+=(--effort "$EFFORT")
cmd+=('Follow the complete committee instructions supplied on stdin. Return only the requested structured response.')

# Python is already required by the library; GNU timeout is not on stock macOS,
# and without it this call used to run with no deadline at all.
command -v python3 >/dev/null || die 'python3 is required to enforce --timeout'
# Publish only a complete answer. A failed run leaves no file, so a retry can use
# the same path.
RESULT="$(mktemp "${TMPDIR:-/tmp}/claude-member.XXXXXX")"
trap 'rm -f "$RESULT"' EXIT
CODE=0
(cd "$WORKDIR" && python3 -c '
import os, signal, subprocess, sys
seconds = int(sys.argv[1])
process = subprocess.Popen(sys.argv[2:], start_new_session=True)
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
' "$TIMEOUT_SECONDS" "${cmd[@]}" < "$PROMPT_FILE" > "$RESULT") || CODE=$?
if [[ "$CODE" -ne 0 ]]; then
  cat "$RESULT" >&2
  printf 'claude-member: Claude exited %s (124 is a timeout); %s was not written\n' "$CODE" "$OUT" >&2
  exit "$CODE"
fi
[[ -s "$RESULT" ]] || die 'model returned no final message'
cat "$RESULT" > "$OUT"
