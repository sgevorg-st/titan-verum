#!/usr/bin/env bash
# Gathers facts for the morning brief. Read-only against remotes (git fetch + gh reads).
# Prints a raw report; Claude summarizes it. State lives in jobs/state/ (gitignored).
# What to follow comes from config/watch.json (focus) and jobs/repos.txt.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
STATE="$ROOT/jobs/state"; mkdir -p "$STATE/snap"
SINCE_DEFAULT="2 days ago"
ST="$HOME/work/st"
cfg() { python3 -c "import json,sys;d=json.load(open('$ROOT/config/watch.json')).get('focus',{});exec(sys.argv[1])" "$1"; }

echo "# Morning check raw report $(date '+%Y-%m-%d %H:%M')"

echo; echo "## Repo changes since last check"
cat "$ROOT/jobs/repos.txt" | while read -r r; do
  [ -n "$r" ] || continue
  d="$ST/${r#*/}"
  [ -d "$d/.git" ] || { echo "### $r: NOT CLONED"; continue; }
  git -C "$d" fetch --quiet origin 2>/dev/null || { echo "### $r: fetch failed"; continue; }
  br=$(git -C "$d" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null | sed 's#origin/##'); br=${br:-master}
  head=$(git -C "$d" rev-parse "origin/$br")
  sf="$STATE/${r#*/}.sha"; last=$(cat "$sf" 2>/dev/null || true)
  if [ "$last" = "$head" ]; then echo "### $r ($br): no change"; continue; fi
  if [ -n "$last" ] && git -C "$d" cat-file -e "$last" 2>/dev/null; then range="$last..origin/$br"; args=(); else range="origin/$br"; args=(--since="$SINCE_DEFAULT"); fi
  echo "### $r ($br): $(git -C "$d" rev-list --count ${args[@]+"${args[@]}"} "$range") commits"
  git -C "$d" log ${args[@]+"${args[@]}"} --no-merges --format='- %h %ad %an: %s' --date=short "$range" | head -25
  echo "$head" > "$sf"
done

P_REPO=$(cfg "print(d.get('pipeline',{}).get('repo',''))")

echo; echo "## Focus PRs and tickets (config/watch.json focus)"
cfg "[print(p['repo'], p['number']) for p in d.get('prs',[])]" | while read -r repo n; do
  gh pr view "$n" -R "$repo" --json number,title,state,updatedAt,reviewDecision --jq '"#\(.number) \(.state) \(.reviewDecision) updated \(.updatedAt): \(.title)"' 2>&1 | sed "s#^#$repo #"
done
if [ -n "$P_REPO" ]; then
  cfg "[print(t) for t in d.get('tickets',[])]" | while read -r t; do
    gh pr list -R "$P_REPO" --search "$t" --state all --json number,title,state,url --jq ".[]|\"$t: \(.state) #\(.number) \(.title) \(.url)\"" 2>&1 | head -5
  done
fi

if [ -n "$P_REPO" ]; then
  echo; echo "## $P_REPO: pipeline runs (latest 5 each)"
  cfg "[print(w) for w in d.get('pipeline',{}).get('workflows',[])]" | while IFS= read -r w; do
    echo "- $w"; gh run list -R "$P_REPO" --workflow "$w" -L 5 --json conclusion,status,displayTitle,createdAt --jq '.[]|"    \(.createdAt) \(.status)/\(.conclusion) \(.displayTitle)"' 2>&1 | head -5
  done

  echo; echo "## Watch-list drift (diff vs last snapshot)"
  snap() { # name, content-producing command
    local n="$1"; shift; local f="$STATE/snap/$n.txt"; "$@" > "$f.new" 2>&1
    if [ -f "$f" ]; then if diff -q "$f" "$f.new" >/dev/null; then echo "- $n: unchanged"; else echo "- $n: CHANGED"; diff "$f" "$f.new"; fi; else echo "- $n: first snapshot"; cat "$f.new"; fi
    mv "$f.new" "$f"
  }
  TEAM=$(cfg "print(d.get('pipeline',{}).get('approverTeam',''))")
  RCFG=$(cfg "print(d.get('pipeline',{}).get('releaseConfig',''))")
  LOCAL="$ST/${P_REPO#*/}"
  [ -n "$TEAM" ] && snap approvers-team gh api "orgs/${P_REPO%%/*}/teams/$TEAM/members" --jq '.[].login'
  snap github-env-reviewers gh api "repos/$P_REPO/environments" --jq '.environments[]|{name,r:[.protection_rules[]?|select(.type=="required_reviewers")|.reviewers[]?|(.reviewer.login//.reviewer.slug)]}|tostring'
  if [ -n "$RCFG" ] && [ -d "$LOCAL/.git" ]; then
    def=$(git -C "$LOCAL" symbolic-ref --short refs/remotes/origin/HEAD 2>/dev/null || echo origin/master)
    snap release-config sh -c "git -C '$LOCAL' show '$def:$RCFG' | sed -n '/^release_lanes:/,\$p'"
  fi
fi

echo; echo "## Jira (do via Atlassian MCP): $(cfg "print(', '.join(d.get('tickets',[])) or 'no focus tickets set')") status/comments"
echo "## Slack (do via Slack MCP): channels in config/watch.json slack"
