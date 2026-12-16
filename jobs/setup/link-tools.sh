#!/usr/bin/env bash
# Links the thread tooling configs: tmux (rendered with this repo's path), worktrunk, lazygit, delta.
# Existing files are moved to <file>.bak first. Safe to re-run. Only run after the user says yes.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
MB="$ROOT/mac-bootstrap"
backup() { [ -e "$1" ] && [ ! -L "$1" ] && mv "$1" "$1.bak" && echo "backed up $1" || true; }
link() { mkdir -p "$(dirname "$2")"; backup "$2"; ln -sfn "$1" "$2"; echo "linked $2"; }

# tmux: rendered copy (needs this repo's absolute path)
backup "$HOME/.tmux.conf"; rm -f "$HOME/.tmux.conf"
sed "s#__ROOT__#$ROOT#g" "$MB/tmux/tmux.conf" > "$HOME/.tmux.conf"; echo "wrote ~/.tmux.conf"
link "$MB/worktrunk/config.toml" "$HOME/.config/worktrunk/config.toml"
link "$MB/lazygit/config.yml" "$HOME/Library/Application Support/lazygit/config.yml"
git config --global --get-all include.path | grep -qx "$MB/git/delta.gitconfig" || \
  git config --global --add include.path "$MB/git/delta.gitconfig"
echo "delta included in git config"
