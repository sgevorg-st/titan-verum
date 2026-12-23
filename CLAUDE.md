# titan-verum

Self-updating groundtruth for ServiceTitan, plus a working surface for one engineer: one hub thread and worker threads in tmux.
The owner is in `config/me.json` (name, role, timezone). If that file is missing, setup has not run: follow `SETUP.md`.

- `brain/`: company knowledge, generated from code where possible. Code on main is the truth; docs are hints.
- `desk/`: the owner's working surface: todos, briefs, `execution/<day>/<task>.md` pages.
- `jobs/`: machinery (routines, generators, prompts). `site/`: local viewer at http://localhost:<site_port>.
- `config/`: `me.json` (personal, gitignored) and `watch.json` (what the monitors and maps follow).
- Style: short bullets, top-down, no text blobs. Cite sources (repo@sha path).
- **Page format** (task pages, scopes, analyses; example: `brain/st-rnd/index.md`):
  - Up top, open: **The story in one screen**, about five plain lines (what we want, what this is, where we are, the catch, the open question). Then any facts the owner needs up front (dependencies, dates) and the questions they asked for.
  - **No unasked recommendations, plans, timelines or "do X first" lines.** Give them only when the owner asks (or the task is a `/scope`, whose Direction is the ask). Facts and open questions only; each extra opinion is noise.
  - Below, **Why / how**: one section per topic. Each starts with **In short:** 1–3 plain sentences at the problem's level, then the facts folded in `<details><summary>Why / how</summary>` … `</details>` (blank line after `<summary>` and before `</details>`).
  - Facts keep `read`/`inferred` labels and citations; they back the story, they don't build it.
- Commit then push. Never `git add -A`; add the files you changed.
- **The owner's name only (hard rule):** no `Co-Authored-By: Claude` or any Claude line in commits, PRs or posts. Jira/Slack/Confluence writes through the Claude connectors show "Claude with <owner>": say so before posting and let the owner choose (post that way, or draft for them to post).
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
- Do not edit `brain/`, `desk/todos/`, `site/`, `jobs/` or other pages. Exception: a hub-started thread named `brain-<topic>` may also edit `brain/`, `jobs/tech-map/`, `jobs/product-map/` and `desk/automations/automations.json`, code-grounded only. A hub-started thread named `site-<topic>` may also edit `site/`. Put suggestions in your page under "For the hub".
- Ask the owner before: pushing a target-repo branch, opening a PR, posting in Slack/Jira/email, installing anything.
- Never mark a todo done, close your task, or remove your threads row, even when the owner says "get it done". Finish the work, write done / found / open, ring, and stop. The owner reviews; the hub closes. Hooks block todo, threads and other non-page edits and commits.
- Never start, fork or message other threads; only the hub does. If the owner asks you for a new thread, tell them to ask the hub. A hook blocks it anyway.
- When you need the owner, say so plainly and stop; your tmux tab gets flagged.
- Before closing: page has done / found / open, all committed.
