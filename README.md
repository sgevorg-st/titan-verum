# titan-verum

Self-updating groundtruth for ServiceTitan.

- **Brain:** ST architecture and product maps (L0–L3, F0–F2), generated from code on main and kept current by routines.
- **Briefs:** Slack, GitHub, email and repo changes, summarized for you on a schedule.
- **Do:** a todo list that automations suggest into; you approve.
- **Threads:** a hub Claude plus worker Claudes in tmux, with `/scope` and `/build` skills for product work.

**Start:** clone it, `cd titan-verum`, run `claude`, say **"set me up"**. Claude follows `SETUP.md` and asks you a few questions.

Everything runs locally: the site binds to 127.0.0.1, and private text stays in `~/.titan-verum`. Nothing is posted or sent for you.
