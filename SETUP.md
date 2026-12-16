# SETUP: for Claude

You are setting up titan-verum for a new owner. They said something like "set me up". Follow these steps in order.

**How to run setup**
- Ask one short question at a time. Offer a detected or default answer they can accept with "yes".
- Before installing anything, list it and get one yes. Never type passwords, tokens or codes; the owner does that.
- Never post, send or message anyone. Never push anything except this repo.
- Keep a short log of what you did; it becomes `desk/execution/<today>/setup.md` at the end.

## 1 · Check the machine

Run these and report one line each (✓ or what's missing):
- macOS, `brew --version`, `git --version`, `python3 --version` (3.10+), `tmux -V`, `claude --version`.
- `gh auth status`: must be logged in to github.com with access to the `servicetitan` org. Test with `gh api orgs/servicetitan --jq .login`. If it fails, ask the owner to run `! gh auth login` and authorize SSO for servicetitan.
- Claude connectors: search your tools for Slack, Atlassian, Gmail and Google Calendar (ToolSearch: "slack", "atlassian", "gmail", "calendar"). For each missing one, ask the owner to connect it in Claude (Settings → Connectors) and restart this session. Slack and Atlassian are needed; Gmail and Calendar are optional.

Missing tools: offer `brew bundle --file=mac-bootstrap/Brewfile` (git, gh, tmux, worktrunk, delta, lazygit, JetBrains Mono).

## 2 · Who you are: `config/me.json`

Copy `config/me.example.json` to `config/me.json`, then fill it one question at a time:
- `name`, `first`, `email`: ask; offer `git config user.name` / `user.email` as defaults.
- `github`: detect with `gh api user --jq .login`; confirm.
- `slack_user_id`: find with the Slack connector (`slack_search_users` by name or email); confirm the match.
- `role`: one line, for example "staff engineer, AgentOS".
- `timezone`, `tz_label`: detect with `readlink /etc/localtime`; confirm.
- `site_port`: default 8765; check it's free with `lsof -iTCP:<port> -sTCP:LISTEN`; pick the next free one if not.
- `hub_session_id`: leave empty for now (step 8).
- `tmux_session`, `hub_tab`: defaults `st` and `hub`; keep them unless the owner already uses those names. The thread guards read `hub_tab`.

`config/me.json` is gitignored: it stays on this Mac.

Then turn on the commit guard (workers may commit only their task page): `git config core.hooksPath jobs/hooks/git`.

## 3 · What to watch: `config/watch.json` and `jobs/repos.txt`

The starter values follow AgentOS. Show each list briefly and ask keep / remove / add:
- **Repos** (`jobs/repos.txt`): what the morning check and maps follow.
- **Slack channels** (`slackScope`): `full` = read everything, `summary` = one line each, `count` = just counts. Use `slack_list_user_channels` to show which channels they're actually in, and suggest tiers for the rest.
- **Followed voices** (`followedVoices.people`): people whose posts become Direction reading suggestions (leaders, architects). Look up each Slack id.
- **Focus** (`focus.tickets`, `focus.prs`): Jira keys and PRs they're working on now. Empty is fine.
- **GitHub** (`github.alwaysInvolved`): repos or ticket keys that always count as "involves me".
- **Email monitor**: off by default. Turn it on only if they want it (`email.enabled: true`, and later step 7).

Commit `config/watch.json` and `jobs/repos.txt` with a message like `setup: watch list`.

## 4 · Code

- `./clone-repos.sh` clones `jobs/repos.txt` into `~/work/st`; the jobs and maps read code from there. Say how many repos it will clone, then run it after a yes.

## 5 · Thread tooling (optional, ask)

- `jobs/setup/link-tools.sh` writes `~/.tmux.conf` and links worktrunk, lazygit and delta configs. Anything existing is backed up to `.bak` first. Ask before running it; skip it if they already have a tmux setup they like.

## 6 · First brain refresh

- `python3 jobs/tech-map/build.py --check`: diagrams match their generators (should print "same" for every page).
- `python3 jobs/product-map/graph.py --check`: the product map builds from the fresh clones.
- `./jobs/run.sh tech-map weekly`: compares every watched path with the version the brain cites and has Claude update pages that changed. Takes a few minutes and uses Claude tokens; ask before running. Results land in `~/.titan-verum/state/tech-map/brief.md` and a local commit.

## 7 · Routines (launchd, they run without Claude open)

Explain in one line each, then ask which to install (recommend all except email):

| Job | When (Mac local time) | Does |
|---|---|---|
| `site` | always on | the local site |
| `morning-check` | weekdays 09:17 | repo changes, deploys, focus tickets, brief |
| `slack-monitor` | weekdays 08:45, 18:30 | Slack brief by tier, asks of you first |
| `slack-pulse` | weekdays hourly 10:05–21:05 | only things that can't wait |
| `github-digest` | weekdays hourly 10:20–21:20 | your GitHub notifications, involved first |
| `tech-map-weekly`, `tech-map-daily` | Mon, Wed, Fri 08:30 (full sweep); Tue, Thu 08:50 (hot paths) | keeps the brain current from code |
| `email-monitor` | weekdays 08:50, 18:35 | inbox triage (only if they opted in) |

- Install: `jobs/launchd/install.sh install <job>` (or `all` = site, morning-check, slack-monitor, slack-pulse; then name the others).
- Email: `mkdir -p ~/.titan-verum/state && touch ~/.titan-verum/state/email.enabled`, then install `email-monitor`.
- If their hours differ, edit the `StartCalendarInterval` blocks in `jobs/launchd/com.titan-verum.<job>.plist` before installing.
- Set `status` to `scheduled` (or `running` for site) for each installed job in `desk/automations/automations.json`.

## 8 · Open it

- Find this session's id: the newest `*.jsonl` under `~/.claude/projects/` for this repo's folder; save its name (without `.jsonl`) as `hub_session_id` in `config/me.json`.
- Check `jobs/launchd/install.sh status`, then open `http://localhost:<site_port>`.
- Write `desk/execution/<today>/setup.md`: what was set up, what was skipped, open items. Add a done todo for it with `python3 site/todos.py add "titan-verum setup" --list setup --day <today> --source manual`, mark it done (`python3 site/todos.py done <id>`), commit and push.

## 9 · Tell them how it works (5 bullets, no more)

- **Briefs** arrive on their own (morning, evening, hourly pulses) on the site's Briefs page; asks of them come first.
- **Do**: automations only *suggest* todos; they tick the ones that matter. Work in progress = a page under `desk/execution/`.
- **Brain**: the ST maps (L0–L3, product F0–F2) refresh from code; changes show up in the morning brief.
- **Threads**: `tmux new -s <tmux_session> -n <hub_tab>` (values from `config/me.json`), then `claude` here is the hub; ask the hub to start a worker per task. `/scope` then `/build` for product work.
- **Change anything** by asking the hub: channels, voices, schedules, new pages.
