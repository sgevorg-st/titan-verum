# Sync from the workstation

titan-verum started as a copy of the workstation repo. Brain and engine changes made there come over with one script.

## Run it

1. `python3 jobs/sync/from-workstation.py`: dry run. Lists each workstation file changed since `state.json`, and what would happen to it.
2. `python3 jobs/sync/from-workstation.py --apply`: writes the files. No commit.
3. Fix what it reports:
   - **CONFLICTS:** open the file, keep titan-verum's templating (owner, config, `com.titan-verum.*`), take the workstation's new content.
   - **manual:** run the printed `git diff` and port it by hand (automations registry, threads page, `sources.json` → `config/watch.json`).
   - **scrub hits:** personal words left after the replacements. Rewrite them (for example "him" → "them").
4. Check, then commit, push, and set `state.json` to the sha it printed.

## Checks

- `python3 jobs/tech-map/build.py --check`: every diagram page prints `same`.
- `grep -rnE '^(<<<<<<<|>>>>>>>)' --exclude-dir=.git .`: no markers left.
- Site on a spare port (`site/run.sh 8799`): the changed pages render; no console errors.
- If a guard changed (`jobs/hooks/`, `site/todos.py`): from a non-hub tmux tab, a todo write is refused and a task-page edit is allowed. A worker can't open a test tab (the hub-only hook blocks `tmux new-…`), so put a stub `tmux` first on `PATH` that prints the tab name you want to test (e.g. `site-test`, `brain-test`) and run the guards with it.

## How files map (`map.json`)

- **1:1 (merged, renames applied):** `brain/` (except `briefs/`), `jobs/tech-map/`, `jobs/product-map/`, `jobs/hooks/`, `site/`, `.claude/`, `CLAUDE.md`, `jobs/run.sh`, `jobs/launchd/` (`com.workstation.*` → `com.titan-verum.*`).
- **Templated here, kept by the 3-way merge:** CLAUDE.md, skills, run.sh, install.sh, prompts, `site/app.js`, `brain/st-ai-team` team pages (Yerevan time, roles not "your manager").
- **Rewritten on the way in:** `~/.workstation` → `~/.titan-verum`, `jobs/sources.json` → `config/watch.json`, "Gev" → "the owner", "SKY-1500: " → "TitanLens delivery: ".
- **Filtered:** `jobs/tech-map/watch.json` drops entries that only feed `ai-mindshare/` pages, and strips those pages from shared entries.
- **Never:** `desk/` content, `fleet/` and its agent definitions (`.claude/agents/hex-*`, `iris-*`, `.claude/skills/hex/`, `iris/`), `brain/briefs/`, ai-mindshare, `jobs/mindshare/`, `jobs/local/` (one person's local-env switch), `jobs/team-timeline/` (one team's Jira tracker), personal dotfiles.
- **Only here:** `config/`, `jobs/lib/me.py`, `jobs/hooks/thread.sh` (hub tab from `config/me.json`), `SETUP.md`, `jobs/sync/`.

New personal paths or words in the workstation go into `map.json` (`skip`, `replace_text`, `scrub`) before the next run.
