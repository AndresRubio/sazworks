#!/bin/sh
# Copy the files GitHub Pages should publish into a new directory.
# Anything not listed here (docs/, scripts/, README.md) stays unpublished.
set -eu
[ $# -eq 1 ] || { echo "usage: $0 OUTPUT_DIR" >&2; exit 2; }
repo=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$1"
out=$(cd "$1" && pwd)
cd "$repo"
cp -R index.html styles.css script.js favicon.ico favicon.svg assets es legal "$out/"
# Present only once the custom domain is set up (see README).
if [ -f CNAME ]; then cp CNAME "$out/"; fi
find "$out" -name .DS_Store -delete
