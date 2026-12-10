#!/usr/bin/env bash
# Put the repo back to the demo starting point: main branch, planted bug, no extra branches or files.
# If GitHub is connected, also deletes demo branches there (which closes their pull requests).
set -euo pipefail
cd "$(dirname "$0")"
git checkout -q -f main
git reset -q --hard demo-start
git for-each-ref --format='%(refname:short)' refs/heads | { grep -vx main || true; } | xargs -r git branch -q -D
git clean -qfd -e .venv -e .env
rm -rf out && mkdir -p out
if git remote get-url origin >/dev/null 2>&1; then
  git fetch -q --prune origin 2>/dev/null || true
  git for-each-ref --format='%(refname:lstrip=3)' refs/remotes/origin | { grep -vxE 'main|HEAD' || true; } \
    | while read -r b; do git push -q origin --delete "$b" && echo "Deleted GitHub branch $b (its pull request closes)"; done
fi
echo "Reset to demo-start on main. Expect 1 failing test (the planted bug)."
