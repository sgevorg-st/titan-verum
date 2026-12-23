#!/usr/bin/env bash
# Weekly refresh of brain/st-rnd (how ST R&D runs Q4+, and why AgentOS looks like this).
#   jobs/tech-map/rnd/run.sh            1 facts (headless Claude: tracker datasets + two Slack channels, read only)
#                                       2 diff.py (no LLM: what moved, brief, auto blocks on the pages)
#                                       3 pages (headless Claude, only if something moved) → commit "rnd-map: …"
#   jobs/tech-map/rnd/run.sh --no-llm   skip steps 1 and 3; re-run the diff and blocks on the current facts
# Headless claude -p has no claude-artifacts tools, so the tracker part (exec feedback, milestones) is refreshed only
# when the facts step runs in an interactive session; otherwise last week's file is kept and the brief says it is stale.
# Read only everywhere outside this repo. Commits, never pushes. Log: ~/.titan-verum/logs/rnd-map-*.log
# Brief for the morning check: ~/.titan-verum/state/rnd-map/brief.md
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
WS="$HOME/.titan-verum"; ST="$WS/state/rnd-map"; mkdir -p "$WS/logs" "$ST/prev"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
LOG="$WS/logs/rnd-map-$(date +%Y%m%d-%H%M).log"
cd "$ROOT" || exit 1
J=jobs/tech-map/rnd
mkdir -p "$J/facts"
NOLLM=""; [ "${1:-}" = "--no-llm" ] && NOLLM=1
RUN_TS="$(date +%s)"
SINCE_TS="$(cat "$ST/last_ts" 2>/dev/null || echo $((RUN_TS - 7*86400)))"
NOW="NOW: local $(date '+%Y-%m-%d %H:%M %Z'), ISO $(date '+%Y-%m-%dT%H:%M%z'). SINCE_TS: $SINCE_TS. Use these; do not run date."
DENY=(Bash mcp__claude-artifacts__db_write mcp__claude-artifacts__db_write_files mcp__claude-artifacts__db_str_replace mcp__claude-artifacts__publish_version mcp__claude-artifacts__publish_files mcp__claude-artifacts__edit_version
  mcp__claude_ai_Slack__slack_send_message mcp__claude_ai_Slack__slack_send_message_draft mcp__claude_ai_Slack__slack_schedule_message mcp__claude_ai_Slack__slack_add_reaction)
SLACK_FAILED=""; DASH_STALE=""
# restore one facts file to last run's copy (or drop it if there was none)
restore() { if [ -f "$ST/prev/$1.json.next" ]; then cp "$ST/prev/$1.json.next" "$J/facts/$1.json"; else rm -f "$J/facts/$1.json"; fi; }
# validate one facts file; the checks are in check() below
valid() {
  python3 - "$J/facts/$1.json" "$1" >>"$LOG" 2>&1 <<'PY'
import json, re, sys
d = json.load(open(sys.argv[1]))
assert not d.get("error"), "error: " + str(d.get("error"))
if sys.argv[2] == "dashboard":
    items = d["exec_feedback"]["items"]
    assert items and all(i.get("initiative") is None or re.fullmatch(r"FY27-\d+", i["initiative"]) for i in items), "bad exec items"
    assert all(i.get("status") in ("open", "closed") for i in items), "bad status"
    assert d["milestones"]["items"], "no milestones"
else:
    assert {c["id"] for c in d["channels"]} >= {"C0C6G940DPE", "C0CLLMK9MH6"}, "missing channel"
print(sys.argv[2], "valid")
PY
}

if [ -z "$NOLLM" ]; then
  # this run's starting files: the restore point, and "prev" for the diff
  rm -f "$ST"/prev/*.next
  for f in dashboard slack; do [ -f "$J/facts/$f.json" ] && cp "$J/facts/$f.json" "$ST/prev/$f.json.next"; done
  TOOLS=(Read "Edit($J/facts/dashboard.json)" "Edit($J/facts/slack.json)"
    mcp__claude-artifacts__db_get mcp__claude-artifacts__read_asset mcp__claude-artifacts__get_artifact
    mcp__claude_ai_Slack__slack_read_channel mcp__claude_ai_Slack__slack_read_thread)
  claude -p "$NOW

$(cat "$J/prompt-facts.md")" --allowedTools "${TOOLS[@]}" --disallowedTools "${DENY[@]}" --permission-mode dontAsk \
    --no-session-persistence --output-format text </dev/null >>"$LOG" 2>&1
  echo "facts exit $?" >>"$LOG"
  # a bad write must not break the pages: keep the last good file
  valid slack || { SLACK_FAILED=1; restore slack; echo "slack facts invalid; restored" >>"$LOG"; }
  if [ -f "$ST/prev/dashboard.json.next" ] && cmp -s "$J/facts/dashboard.json" "$ST/prev/dashboard.json.next"; then
    DASH_STALE=1; echo "dashboard not refreshed (tracker tools unavailable headless)" >>"$LOG"
  elif ! valid dashboard; then
    DASH_STALE=1; restore dashboard; echo "dashboard facts invalid; restored" >>"$LOG"
  fi
  # last run's dashboard becomes prev for the diff
  [ -f "$ST/prev/dashboard.json.next" ] && mv "$ST/prev/dashboard.json.next" "$ST/prev/dashboard.json"
  rm -f "$ST"/prev/*.next
fi

python3 "$J/diff.py" ${SLACK_FAILED:+--slack-failed} ${DASH_STALE:+--dashboard-stale} >>"$LOG" 2>&1 || { echo "diff failed" >>"$LOG"; exit 1; }

if [ -z "$NOLLM" ] && python3 -c "import json,sys;sys.exit(0 if json.load(open('$J/facts/changes.json'))['prose_review'] else 1)"; then
  TOOLS=(Read "Edit(brain/st-rnd/*.md)" "Edit(/$ST/brief.md)")
  claude -p "$NOW

$(cat "$J/prompt-pages.md")

\`\`\`json
$(cat "$J/facts/changes.json")
\`\`\`" --allowedTools "${TOOLS[@]}" --disallowedTools "${DENY[@]}" --permission-mode dontAsk \
    --add-dir "$WS" --no-session-persistence --output-format text </dev/null >>"$LOG" 2>&1
  echo "pages exit $?" >>"$LOG"
fi

# next week reads Slack from this run on (only after a good Slack read)
[ -z "$NOLLM" ] && [ -z "$SLACK_FAILED" ] && echo "$RUN_TS" > "$ST/last_ts"

FILES=(brain/st-rnd "$J/facts")
git add -- "${FILES[@]}"
# commit only these paths, never whatever else happens to be staged
git diff --cached --quiet -- "${FILES[@]}" || git commit -m "rnd-map: $(date '+%Y-%m-%d %H:%M')" -- "${FILES[@]}" >>"$LOG" 2>&1
echo "done" >>"$LOG"
