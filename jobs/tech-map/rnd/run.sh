#!/usr/bin/env bash
# Weekly refresh of brain/st-rnd (how ST R&D runs Q4+, and why AgentOS looks like this).
#   jobs/tech-map/rnd/run.sh            1 slack   (claude -p): two channels' new posts and busy threads; checks the Slack sources
#                                       2 tracker (claude in a pty): exec feedback + milestones; checks the artifact and doc sources
#                                       3 diff.py (no LLM): what moved, brief, auto blocks, Sources on every page from sources.json
#                                       4 pages   (claude in a pty, only if something moved): fix page lines, add new sources
#                                       5 diff.py --sources-only, then commit "rnd-map: …"
#   jobs/tech-map/rnd/run.sh --no-llm   only step 3, on the current facts
# Why a pty: claude -p gets no claude-artifacts tools; an interactive session does. Steps 2 and 4 run interactive
# claude under `script` with an allowlist, wait for a done file in jobs/tech-map/rnd/run/, then end the session.
# Read only everywhere outside this repo. Commits, never pushes. Log: ~/.titan-verum/logs/rnd-map-*.log
# Brief for the morning check: ~/.titan-verum/state/rnd-map/brief.md
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
WS="$HOME/.titan-verum"; ST="$WS/state/rnd-map"; mkdir -p "$WS/logs" "$ST/prev"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
export TERM="${TERM:-xterm-256color}"   # launchd gives none; the pty sessions need one
LOG="$WS/logs/rnd-map-$(date +%Y%m%d-%H%M).log"
cd "$ROOT" || exit 1
J=jobs/tech-map/rnd; R="$J/run"
mkdir -p "$J/facts" "$R"
NOLLM=""; [ "${1:-}" = "--no-llm" ] && NOLLM=1
PTY_MAX="${RND_PTY_MAX:-900}"   # seconds per pty step
RUN_TS="$(date +%s)"
SINCE_TS="$(cat "$ST/last_ts" 2>/dev/null || echo $((RUN_TS - 7*86400)))"
NOW="NOW: local $(date '+%Y-%m-%d %H:%M %Z'), ISO $(date '+%Y-%m-%dT%H:%M%z'). SINCE_TS: $SINCE_TS. Use these; do not run date."
DENY=(Bash AskUserQuestion mcp__claude-artifacts__db_write mcp__claude-artifacts__db_write_files mcp__claude-artifacts__db_str_replace
  mcp__claude-artifacts__publish_version mcp__claude-artifacts__publish_files mcp__claude-artifacts__edit_version mcp__claude-artifacts__delete_artifact
  mcp__claude_ai_Slack__slack_send_message mcp__claude_ai_Slack__slack_send_message_draft mcp__claude_ai_Slack__slack_schedule_message mcp__claude_ai_Slack__slack_add_reaction
  mcp__claude_ai_Google_Drive__update_file mcp__claude_ai_Google_Drive__trash_file mcp__claude_ai_Google_Drive__share_file mcp__claude_ai_Google_Drive__create_file)
SLACK_FAILED=""; DASH_STALE=""
log() { echo "$(date '+%H:%M:%S') $*" >>"$LOG"; }
# restore one facts file to last run's copy (or drop it if there was none)
restore() { if [ -f "$ST/prev/$1.json.next" ]; then cp "$ST/prev/$1.json.next" "$J/facts/$1.json"; else rm -f "$J/facts/$1.json"; fi; }
# validate one facts file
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
# run an interactive claude session unattended: run_pty <name> <prompt> <allowed tools...>
# it must end by writing $R/<name>.done; returns 1 if it didn't within PTY_MAX seconds
run_pty() {
  local name="$1" prompt="$2"; shift 2
  rm -f "$R/$name.done"
  script -q /dev/null claude "$prompt" --permission-mode dontAsk --allowedTools "$@" --disallowedTools "${DENY[@]}" \
    </dev/null >/dev/null 2>&1 &
  local pid=$! waited=0
  while [ ! -f "$R/$name.done" ] && kill -0 "$pid" 2>/dev/null && [ "$waited" -lt "$PTY_MAX" ]; do sleep 5; waited=$((waited + 5)); done
  sleep 2   # let the last write land
  pkill -P "$pid" 2>/dev/null; kill "$pid" 2>/dev/null; wait "$pid" 2>/dev/null
  if [ -f "$R/$name.done" ]; then log "$name: $(cat "$R/$name.done") (${waited}s)"; return 0; fi
  log "$name: no done file after ${waited}s"; return 1
}

if [ -z "$NOLLM" ]; then
  log "start; since $SINCE_TS"
  rm -f "$R"/*.json "$R"/*.done "$R"/pages-brief.md
  # this run's starting files: the restore point, and "prev" for the diff
  rm -f "$ST"/prev/*.next
  for f in dashboard slack; do [ -f "$J/facts/$f.json" ] && cp "$J/facts/$f.json" "$ST/prev/$f.json.next"; done

  # 1 slack (headless)
  TOOLS=(Read "Edit($J/facts/slack.json)" "Edit($R/sources_check.json)"
    mcp__claude_ai_Slack__slack_read_channel mcp__claude_ai_Slack__slack_read_thread)
  claude -p "$NOW

$(cat "$J/prompt-facts.md")

## Slack sources to check
\`\`\`json
$(python3 "$J/diff.py" --checks slack)
\`\`\`" --allowedTools "${TOOLS[@]}" --disallowedTools "${DENY[@]}" --permission-mode dontAsk \
    --no-session-persistence --output-format text </dev/null >>"$LOG" 2>&1
  log "slack exit $?"
  valid slack || { SLACK_FAILED=1; restore slack; log "slack facts invalid; restored"; }

  # 2 tracker (pty: needs the artifact tools)
  TOOLS=(ToolSearch Read "Edit($J/facts/dashboard.json)" "Edit($R/*)"
    mcp__claude-artifacts__db_get mcp__claude-artifacts__read_asset mcp__claude-artifacts__get_artifact
    mcp__claude_ai_Google_Drive__get_file_metadata)
  if run_pty tracker "$NOW

$(cat "$J/prompt-tracker.md")

## Artifact and doc sources to check
\`\`\`json
$(python3 "$J/diff.py" --checks other)
\`\`\`" "${TOOLS[@]}" && ! grep -q "failed" "$R/tracker.done"; then
    valid dashboard || { DASH_STALE=1; restore dashboard; log "dashboard facts invalid; restored"; }
  else
    DASH_STALE=1; restore dashboard; log "tracker step did not finish; kept last dashboard"
  fi
  # last run's dashboard becomes prev for the diff
  [ -f "$ST/prev/dashboard.json.next" ] && mv "$ST/prev/dashboard.json.next" "$ST/prev/dashboard.json"
  rm -f "$ST"/prev/*.next
fi

# 3 diff (no LLM)
CHECKED=""; [ -z "$NOLLM" ] && [ -z "$SLACK_FAILED" ] && CHECKED=1
python3 "$J/diff.py" ${SLACK_FAILED:+--slack-failed} ${DASH_STALE:+--dashboard-stale} ${CHECKED:+--checked} >>"$LOG" 2>&1 || { log "diff failed"; exit 1; }

# 4 pages (pty: may need to open edited artifacts)
if [ -z "$NOLLM" ] && python3 -c "import json,sys;sys.exit(0 if json.load(open('$J/facts/changes.json'))['prose_review'] else 1)"; then
  TOOLS=(ToolSearch Read "Edit(brain/st-rnd/*.md)" "Edit($J/sources.json)" "Edit($R/*)"
    mcp__claude-artifacts__read_artifact mcp__claude-artifacts__get_artifact
    mcp__claude_ai_Google_Drive__read_file_content mcp__claude_ai_Slack__slack_read_thread)
  run_pty pages "$NOW

$(cat "$J/prompt-pages.md")

\`\`\`json
$(cat "$J/facts/changes.json")
\`\`\`" "${TOOLS[@]}" || log "pages step did not finish; its edits so far are kept"
  if [ -s "$R/pages-brief.md" ]; then { echo "- Pages:"; sed 's/^/  /' "$R/pages-brief.md"; } >>"$ST/brief.md"; fi
  [ -f "$R/pages.done" ] || echo "- Pages step did not finish this run (see the log)." >>"$ST/brief.md"
fi

# 5 sources: a bad sources.json edit falls back to the committed one
if ! python3 "$J/diff.py" --sources-only >>"$LOG" 2>&1; then
  log "sources.json invalid after pages; restored"
  git checkout -- "$J/sources.json" 2>>"$LOG"
  python3 "$J/diff.py" --sources-only >>"$LOG" 2>&1
fi

# next week reads Slack from this run on (only after a good Slack read)
[ -z "$NOLLM" ] && [ -z "$SLACK_FAILED" ] && echo "$RUN_TS" > "$ST/last_ts"

FILES=(brain/st-rnd "$J/facts" "$J/sources.json")
git add -- "${FILES[@]}"
# commit only these paths, never whatever else happens to be staged
git diff --cached --quiet -- "${FILES[@]}" || git commit -m "rnd-map: $(date '+%Y-%m-%d %H:%M')" -- "${FILES[@]}" >>"$LOG" 2>&1
log "done"
