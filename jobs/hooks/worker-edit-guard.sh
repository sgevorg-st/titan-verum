#!/bin/bash
# PreToolUse (Edit|Write|NotebookEdit): worker threads may only change their own task page
# in desk/execution/ and files outside this repo (target-repo worktrees, scratch).
# The hub tab, launchd jobs and plain terminals are not affected (see thread.sh).
. "$(dirname "$0")/thread.sh"
[ -z "$win" ] && exit 0
path=$(python3 -c 'import json,sys; i=json.load(sys.stdin).get("tool_input",{}); print(i.get("file_path") or i.get("notebook_path") or "")' 2>/dev/null)
root="${CLAUDE_PROJECT_DIR:-$_tv_root}"
case "$win:$path" in
  brain-*:"$root"/brain/*|brain-*:"$root"/jobs/tech-map/*|brain-*:"$root"/jobs/product-map/*|brain-*:"$root"/desk/automations/automations.json) exit 0 ;;  # hub-started brain threads
  site-*:"$root"/site/*) exit 0 ;;  # hub-started site threads
esac
case "$path" in
  "$root"/desk/execution/*) exit 0 ;;
  "$root"/*) echo "Blocked: thread '$win' may only edit its task page under desk/execution/. Todos, threads, brain, site, jobs and skills are the hub's. Put it under 'For the hub' in your page." >&2; exit 2 ;;
esac
exit 0
