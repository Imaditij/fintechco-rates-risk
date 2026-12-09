#!/usr/bin/env bash
# Put the repo back to the demo starting point in a couple of seconds.
set -euo pipefail
cd "$(dirname "$0")"
git reset -q --hard demo-start
git clean -qfd -e .venv -e .env
rm -rf out && mkdir -p out
echo "Reset to demo-start. Tests should show 1 failing (the planted bug)."
