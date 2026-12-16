#!/usr/bin/env bash
# Runs one monitor unattended with headless Claude Code.
#   jobs/run.sh slack-monitor | slack-pulse | morning-check | email-monitor | github-digest | tech-map <hot|daily|weekly>
# Raw feeds, state and logs live in ~/.titan-verum (outside the repo).
# Prompts use {{KEY}} placeholders filled from config/me.json (jobs/lib/me.py).
# Briefs go to desk/briefs/ and are committed (never pushed) by the prompt itself. Machinery lives in jobs/; brain/ is company knowledge; desk/ is your working surface.
set -u
NAME="${1:?usage: run.sh slack-monitor|slack-pulse|morning-check|email-monitor|github-digest}"
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
WS="$HOME/.titan-verum"
mkdir -p "$WS/logs" "$WS/state" "$WS/feeds"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
PROMPT="$ROOT/jobs/prompts/$NAME.md"
[ -f "$PROMPT" ] || { echo "no prompt for $NAME" >&2; exit 2; }
LOG="$WS/logs/$NAME-$(date +%Y%m%d-%H%M).log"

TOOLS=()
DENY=()
t() { TOOLS+=("$@"); }
slack_read() { t mcp__claude_ai_Slack__slack_read_channel mcp__claude_ai_Slack__slack_read_thread mcp__claude_ai_Slack__slack_search_channels mcp__claude_ai_Slack__slack_search_users mcp__claude_ai_Slack__slack_read_user_profile mcp__claude_ai_Slack__slack_list_user_channels mcp__claude_ai_Slack__slack_search_public_and_private; }
jira_read() { t mcp__claude_ai_Atlassian_MCP__searchJiraIssuesUsingJql mcp__claude_ai_Atlassian_MCP__getJiraIssue mcp__claude_ai_Atlassian_MCP__listJiraIssueComments mcp__claude_ai_Atlassian_MCP__getAccessibleAtlassianResources; }
# one rule per argument; Edit(...) rules cover Write too. Absolute paths start with //
base() {
  t "Read" "Edit(/$WS/**)" "Edit(desk/briefs/**)"
  t "Bash(git add desk/briefs/*)" "Bash(git commit *)" "Bash(git status*)" "Bash(git log *)"
  t "Bash(python3 site/todos.py suggest *)" "Bash(python3 site/todos.py list*)" "Bash(date*)"
}

case "$NAME" in
  slack-monitor|slack-pulse) base; slack_read ;;
  morning-check)
    base; slack_read; jira_read
    t "Bash(./jobs/morning-check.sh*)" "Bash(gh api *)" "Bash(gh run list *)" "Bash(gh pr list *)" "Bash(git -C *)" "Bash(git fetch*)"
    t "Bash(git add brain/*)" "Edit(brain/**)" ;;
  email-monitor)
    [ -f "$WS/state/email.enabled" ] || { echo "email monitor is not enabled (see the Automations page on the site)" >&2; exit 3; }
    base
    while IFS= read -r line; do [ -n "$line" ] && t "$line"; done < "$ROOT/jobs/email.tools" 2>/dev/null || true
    # marking routine mail read (removing UNREAD only) is allowed solely when triage is switched to "apply"
    if [ "$(python3 -c "import json;print(json.load(open('$ROOT/config/watch.json')).get('email',{}).get('triage','dry-run'))" 2>/dev/null)" = "apply" ]; then
      t mcp__claude_ai_Gmail__unlabel_thread
    fi ;;
  github-digest)
    # source of truth is GitHub's notification list via gh, never email. Reads only; the one write (mark a thread read)
    # is allowed solely when github.triage is switched to "apply".
    base
    t "Bash(gh api notifications)" "Bash(gh api notifications --jq *)" "Bash(gh pr view *)"
    DENY=("Bash(gh api *-X DELETE*)" "Bash(gh api *-X PUT*)" "Bash(gh api *-X POST*)" "Bash(gh api *--method*)" "Bash(gh api *-f *)" "Bash(gh api *-F *)" "Bash(gh api *--input*)" "Bash(gh pr comment*)" "Bash(gh pr review*)" "Bash(gh pr merge*)" "Bash(gh pr edit*)")
    if [ "$(python3 -c "import json;print(json.load(open('$ROOT/config/watch.json')).get('github',{}).get('triage','dry-run'))" 2>/dev/null)" = "apply" ]; then
      t "Bash(gh api -X PATCH notifications/threads/*)"
    else
      DENY+=("Bash(gh api *-X PATCH*)")
    fi ;;
  tech-map)
    # deterministic first: no LLM unless watched code actually changed (see jobs/tech-map/check.py)
    TIER="${2:-daily}"
    cd "$ROOT" && python3 jobs/tech-map/check.py --tier "$TIER" >>"$LOG" 2>&1 || { echo "check failed" >>"$LOG"; exit 1; }
    [ -f "$WS/state/tech-map/pending.json" ] || { echo "no map-relevant changes" >>"$LOG"; exit 0; }
    PROMPT_OVERRIDE="TIER: $TIER
$(python3 "$ROOT/jobs/lib/me.py" render "$PROMPT")"
    t "Read" "Edit(brain/st-tech/**)" "Edit(brain/st-ai-team/**)" "Edit(brain/st-product/**)" "Edit(jobs/tech-map/*.py)" "Edit(jobs/product-map/*.py)" "Edit(/$WS/state/tech-map/**)"
    t "Bash(python3 jobs/tech-map/*)" "Bash(python3 jobs/product-map/*)" "Bash(gh api \"repos/servicetitan/*)" "Bash(gh api repos/servicetitan/*)"
    t "Bash(git add brain/*)" "Bash(git add jobs/tech-map*)" "Bash(git add jobs/product-map*)" "Bash(git commit -m *)" "Bash(git status*)" "Bash(git diff*)"
    DENY=("Bash(gh api *-X *)" "Bash(gh api *--method*)" "Bash(gh api *-f *)" "Bash(gh api *-F *)" "Bash(gh api *--input*)" "Bash(git push*)" "Bash(git add -A*)" "Bash(git add .*)") ;;
  *) echo "unknown monitor $NAME" >&2; exit 2 ;;
esac

cd "$ROOT" || exit 1
NOWLINE="NOW: local $(date '+%Y-%m-%d %H:%M %Z'), unix $(date +%s). Use these; do not try to run date yourself."
PROMPT_TEXT="$NOWLINE

${PROMPT_OVERRIDE:-$(python3 "$ROOT/jobs/lib/me.py" render "$PROMPT")}"
DENYARGS=(); [ "${#DENY[@]}" -gt 0 ] && DENYARGS=(--disallowedTools "${DENY[@]}")
claude -p "$PROMPT_TEXT" --allowedTools "${TOOLS[@]}" ${DENYARGS[@]+"${DENYARGS[@]}"} --permission-mode dontAsk \
  --add-dir "$WS" --no-session-persistence --output-format text </dev/null >>"$LOG" 2>&1
RC=$?
echo "exit $RC" >>"$LOG"
# tech-map: accept the checked state only when the LLM step finished
if [ "$NAME" = tech-map ] && [ "$RC" -eq 0 ]; then python3 "$ROOT/jobs/tech-map/check.py" --ack >>"$LOG" 2>&1; fi

# local macOS notification only (nothing is sent anywhere): first URGENT line, plus a count
N=$(grep -c '^URGENT: ' "$LOG" || true)
if [ "${N:-0}" -gt 0 ]; then
  MSG=$(grep -m1 '^URGENT: ' "$LOG" | sed 's/^URGENT: //' | tr -d '"\\')
  osascript -e "display notification \"$MSG\" with title \"titan-verum: $NAME ($N urgent)\"" >/dev/null 2>&1 || true
fi
exit $RC
