#!/usr/bin/env bash
# Run the portable audit prompt through a coding agent, save the output, score it.
#
#   run-audit.sh <agent> <target-repo> <spec-file> [diff-cmd] [n]
#
#   agent       codex | claude
#   target-repo path to the repo being audited
#   spec-file   path to the spec the diff must satisfy
#   diff-cmd    how to get the diff (default: "git diff HEAD")
#   n           replicates to run (default: 1)
#
# Example, auditing the bundled fixture with Codex, 3 replicates:
#   bin/run-audit.sh codex /tmp/wf1-testbed /tmp/wf1-testbed/SPEC.md "git diff HEAD" 3
#   bin/score-audit.py out/codex-*.md
#
# VERIFY BEFORE FIRST USE: the two invocation lines marked CHECK below. CLI
# surfaces for both agents change between releases, and a wrong flag here
# silently produces an empty audit that scores as 0 recall — which looks like a
# model failure rather than a harness failure. Run each command by hand once.
set -euo pipefail

AGENT="${1:?agent: codex|claude}"
TARGET="${2:?path to repo under audit}"
SPEC="${3:?path to spec file}"
DIFF_CMD="${4:-git diff HEAD}"
N="${5:-1}"

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROMPT_FILE="$HERE/prompts/audit.md"
OUT="$HERE/out"
mkdir -p "$OUT"

[ -f "$PROMPT_FILE" ] || { echo "missing $PROMPT_FILE" >&2; exit 1; }
[ -d "$TARGET" ]      || { echo "no such repo: $TARGET" >&2; exit 1; }
[ -f "$SPEC" ]        || { echo "no such spec: $SPEC" >&2; exit 1; }

# Strip the prompt file's own header (everything above the --- separator),
# leaving just the instructions the agent should receive.
BODY="$(awk 'f{print} /^---$/{f=1}' "$PROMPT_FILE")"

PROMPT="$BODY

## INPUT

Repository under audit: $TARGET
Obtain the diff with: cd $TARGET && $DIFF_CMD
Spec the diff must satisfy: $SPEC

Read the FULL files, not only the diff hunks. Modules the diff does not touch
may still carry the guarantees that decide whether a path is reachable.
"

STAMP="$(date +%Y%m%d-%H%M%S)"
for i in $(seq 1 "$N"); do
  DEST="$OUT/${AGENT}-${STAMP}-r${i}.md"
  echo "[$i/$N] $AGENT -> $DEST" >&2
  case "$AGENT" in
    codex)
      # CHECK: non-interactive invocation for your Codex CLI version.
      codex exec "$PROMPT" > "$DEST"
      ;;
    claude)
      # CHECK: --allowedTools scoping for read-only audit.
      claude -p "$PROMPT" --allowedTools "Read,Grep,Glob,Bash" > "$DEST"
      ;;
    *)
      echo "unknown agent: $AGENT (expected codex|claude)" >&2; exit 2 ;;
  esac
done

echo >&2
echo "scoring $OUT/${AGENT}-${STAMP}-r*.md" >&2
"$HERE/bin/score-audit.py" "$OUT/${AGENT}-${STAMP}"-r*.md
