#!/bin/sh
# The repository's check: run it before pushing. The deploy workflow runs it too.
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
site=$(mktemp -d)
trap 'rm -rf "$site"' EXIT
node --check "$repo/script.js"
"$repo/scripts/build_site.sh" "$site"
python3 -I "$repo/scripts/check_site.py" "$site"
