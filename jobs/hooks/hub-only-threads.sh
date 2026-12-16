#!/bin/bash
# PreToolUse hook (Bash): only the hub tab may start threads.
# Blocks tmux new-window/new-session/split-window and `claude ... --fork-session`/`claude -r`
# when this session runs in any tmux tab other than "hub". Outside tmux it allows everything.
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)
echo "$cmd" | grep -qE 'tmux[^|;&]* (new-window|neww|new-session|new|split-window|splitw|send-keys|send)( |$)|--fork-session|claude +(-r|--resume)( |$)' || exit 0
[ -z "$TMUX_PANE" ] && exit 0
win=$(/opt/homebrew/bin/tmux display -p -t "$TMUX_PANE" '#W' 2>/dev/null)
[ "$win" = "hub" ] && exit 0
echo "Blocked: only the hub starts threads (this is tab '$win'). Tell the owner to ask the hub; put it under 'For the hub' in your page." >&2
exit 2
