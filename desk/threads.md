# Threads

One tmux session (`tmux_session` in `config/me.json`, default `st`). One tab per thread; the hub's tab is named `hub_tab` (default `hub`). Prefix is `Ctrl-a`.

Guards: any other tab is a worker. Workers may edit and commit only `desk/execution/` (a `brain-<topic>` tab also `brain/`, `jobs/tech-map/`, `jobs/product-map/`, the automations registry; a `site-<topic>` tab also `site/`), can't change todos, and can't start threads.

## Active

| Tab | Task page | Repo · branch |
|---|---|---|
| hub | this repo | titan-verum · main |

## Start of day

- Open your terminal, then `tmux a` (or `tmux new -s <tmux_session> -n <hub_tab>` if nothing is running).
- Hub, if not running: `cd <this repo> && claude --resume <hub_session_id from config/me.json>` (plain `claude` the first time; setup saves its id).

## New worker

1. The hub starts workers. By hand: `Ctrl-a c` (new tab), `Ctrl-a ,` (rename it to the task).
2. `cd <this repo> && claude --model claude-opus-5-5 --effort high -n <task> "You are the <task> worker thread. Read CLAUDE.md 'Working as a thread', then desk/execution/<day>/<task>.md, and continue."`
3. Product task: first `/scope <task>: <ticket>`; after your go, a new thread with `/build <task>`. Both start fresh, so the build runs from the page alone. Use Opus at high effort; max only for a genuinely hard one (it burns tokens fast). Fable cost several times more in a side-by-side scope test with no finding that changed the build.
4. Add a row to Active.

Resume an existing worker: `claude --resume` and pick it by name.

## Keys

| Keys | Does |
|---|---|
| `Ctrl-a 1..9` / click tab | switch thread |
| `Ctrl-a w` | all threads, with preview |
| `Ctrl-a c` · `Ctrl-a ,` | new tab · rename tab |
| `Ctrl-a d` | detach; threads keep running, `tmux a` to return |
| `Ctrl-a [` or mouse wheel | scroll back (`q` to exit) |
| `Ctrl-a z` | zoom a pane |
| `Ctrl-a r` | reload tmux config |
| `Ctrl-a W` | every repo and worktree in `~/work/st` and `the folder holding this repo`, changed first; pick a number → lazygit |
| `Ctrl-a g` | lazygit in this pane's folder |

Orange tab = that thread rang the bell and is waiting for you.

## Worktrees and diffs

- One worktree per build thread: `~/work/st/.worktrees/<repo>-<branch>`. Main checkouts stay on the default branch.
- `wt -C ~/work/st/<repo> list`: worktrees of one repo, with changes and ahead/behind.
- `wt -C ~/work/st/<repo> switch -c <branch> --no-cd`: new worktree; `.env`, `node_modules` copied in.
- `wt -C ~/work/st/<repo> remove <branch>`: remove; branch deleted only if merged; `--force` backs up uncommitted work.
- `git diff`, `git show`, `git log -p`: side-by-side via delta when the pane is ≥140 cols; `n`/`N` jump between files.
- In lazygit: arrows to move, `Enter` to open a file's diff, `w` new worktree, `q` quit.

## Closing a worker

1. Its task page has done / found / open and is pushed.
2. Its code is committed on its branch.
3. Tell the hub; then `/exit` and close the tab. Remove its row from Active.
