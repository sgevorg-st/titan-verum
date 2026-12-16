#!/usr/bin/env bash
# Clones every repo listed in jobs/repos.txt into ~/work/st. Safe to re-run.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p "$HOME/work/st"
cat jobs/repos.txt | while read -r r; do
  d="$HOME/work/st/${r#*/}"
  [ -d "$d/.git" ] && echo "have $r" || gh repo clone "$r" "$d"
done
