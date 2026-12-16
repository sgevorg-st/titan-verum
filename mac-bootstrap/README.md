# mac-bootstrap

Tool configs for the thread setup. `SETUP.md` drives this; nothing here runs on its own.

- `Brewfile`: tmux, gh, worktrunk, delta, lazygit.
- `tmux/tmux.conf`: prefix `Ctrl-a`, top status bar, orange tab when a thread waits; `Ctrl-a W` lists every repo/worktree, `Ctrl-a g` opens lazygit.
- `worktrunk/`, `lazygit/`, `git/delta.gitconfig`: worktrees under `~/work/st/.worktrees/`, side-by-side diffs.
- `jobs/setup/link-tools.sh` links them (backs up anything existing to `.bak`).
