#!/bin/bash
# Sourced by the thread guards (hub-only-threads.sh, worker-edit-guard.sh, git/pre-commit).
# Sets $win to this tmux tab's name when it is a worker tab. $win stays empty for the hub tab
# (config/me.json "hub_tab", default "hub"), outside tmux, or when tmux can't answer.
_tv_root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
win=""
if [ -n "$TMUX_PANE" ]; then
  _tmux=$(command -v tmux || ls /opt/homebrew/bin/tmux /usr/local/bin/tmux 2>/dev/null | head -1)
  _hub=$(python3 "$_tv_root/jobs/lib/me.py" get hub_tab 2>/dev/null); _hub=${_hub:-hub}
  [ -n "$_tmux" ] && win=$("$_tmux" display -p -t "$TMUX_PANE" '#W' 2>/dev/null)
  [ "$win" = "$_hub" ] && win=""
fi
