#!/usr/bin/env bash
# PreToolUse hook: before Claude runs any "git commit", run the test suite.
# Exit code 2 blocks the commit and feeds the reason back to Claude.
input="$(cat)"
cmd="$(printf '%s' "$input" | python3 -c 'import sys,json; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)"
case "$cmd" in
  *"git commit"*)
    cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
    PY="./.venv/bin/python"; [ -x "$PY" ] || PY=python3
    if ! out="$("$PY" -m pytest -q 2>&1)"; then
      echo "Commit blocked by FinTechCo policy: tests are failing." >&2
      printf '%s\n' "$out" | tail -n 15 >&2
      exit 2
    fi
    ;;
esac
exit 0
