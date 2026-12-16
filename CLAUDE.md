# titan-verum

Self-updating groundtruth for ServiceTitan, plus a working surface for one engineer: one hub thread and worker threads in tmux.
The owner is in `config/me.json` (name, role, timezone). If that file is missing, setup has not run: follow `SETUP.md`.

- `brain/`: company knowledge, generated from code where possible. Code on main is the truth; docs are hints.
- `desk/`: the owner's working surface: todos, briefs, `execution/<day>/<task>.md` pages.
- `jobs/`: machinery (routines, generators, prompts). `site/`: local viewer at http://localhost:<site_port>.
- `config/`: `me.json` (personal, gitignored) and `watch.json` (what the monitors and maps follow).
- Style: short bullets, top-down, no text blobs. Cite sources (repo@sha path).
- Commit then push. Never `git add -A`; add the files you changed.
- Ask before installs, setup decisions, and anything posted, sent or pushed outside this repo.
- Todos: never add on your own; suggest what and why in one line, the owner approves. Automations only queue suggestions.
- Every action done for the owner (a booking, a setup, a change) gets a done todo plus a short execution page the same day.
- Thread cheat sheet: `desk/threads.md`.

## Brain rules

- Pages hold information only: no "not yet", "sources", or history sections.
- Layers: L0 landscape → L1 platforms → L2 areas → L3 one system (see `brain/st-tech/index.md`). Diagrams are drawn by `jobs/tech-map/*.py`; never hand-edit an SVG.
- Anything added to a page that comes from code gets an entry in `jobs/tech-map/watch.json`, so the routines keep it current.

## Working as a thread (workers)

You are a worker if you were started with `-n <task>` and told so.

- Your task page is `desk/execution/<day started>/<task>.md`. Append to its Timeline (newest day on top, `HH:MM · what`). Never rewrite earlier entries.
- In this repo, change and commit only your task page: `git pull --rebase`, `git add <page>`, commit, push.
- Product work runs in two threads, started by the hub: `/scope <task>` (what to build, why, who must agree; stops for the owner's go), then `/build <task>` (builds the approved scope in its own worktree). Skills: `.claude/skills/scope`, `.claude/skills/build`.
- Do not edit `brain/`, `desk/todos/`, `site/`, `jobs/` or other pages. Put suggestions in your page under "For the hub".
- Ask the owner before: pushing a target-repo branch, opening a PR, posting in Slack/Jira/email, installing anything.
- Never start, fork or message other threads; only the hub does. A hook blocks it anyway.
- When you need the owner, say so plainly and stop; your tmux tab gets flagged.
- Before closing: page has done / found / open, all committed.
