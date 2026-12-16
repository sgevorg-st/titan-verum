#!/bin/bash
# Keep the "changes" tab last. Called by tmux's after-new-window hook with the session name.
# Moves it to a high index, then renumbers so tabs stay 1..N with changes at N.
export PATH=/opt/homebrew/bin:$PATH
s=${1:-st}
tmux list-windows -t "$s" -F '#W' | grep -qx changes || exit 0
tmux move-window -s "$s:changes" -t "$s:99" 2>/dev/null
tmux move-window -r -t "$s:"
