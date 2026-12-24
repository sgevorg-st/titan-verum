# site

Live viewer for `../brain/`. Everything it needs lives in this folder; it only reads the notes (plus writes uploads to `desk/inbox/`).

```
site/run.sh            # http://localhost:<site_port from config/me.json, default 8765>
```

- **Add content:** put any file in `brain/` (any depth) or drag it onto the page (lands in `desk/inbox/`). It shows up in about a second, no rebuild. The green dot in the sidebar means live updates are on.
- **Rendered:** markdown (with `[[wiki]]` links), txt/log, code and config (json, yaml, sh, py, ts, sql...), csv as tables, images, PDF, sandboxed HTML. Anything else is listed with a download link.
- **Panes:** Alt-click any page link to open it as a pane to the right; up to 3 panes side by side (the main page is the first), a 4th replaces the third. Plain click navigates the pane you clicked in; ↗ makes a pane the main page; × or Esc closes. Open panes survive a reload (`localStorage.panes`).
- **Sidebar:** folding sections: the working surface (desk/), Fleet (fleet/, only when that folder exists) and Brain (brain/). Click a section header to fold it; the choice survives reloads (`localStorage.sideSec`). Default: working surface and Fleet open, Brain folded.
- **Connections:** one footer line per page: links, backlinks, related, repos, tickets, open todos.
- **Safety:** binds to 127.0.0.1 only, checks the Host header, serves only `brain/`, `desk/` and `fleet/` (when present), plus any agent definitions listed in `DEF_GLOBS` in `scan.py`, read-only (none by default; no other dotfiles; job machinery lives in `jobs/`, outside the served roots), sandboxes html/svg, uploads never overwrite.
- **Todos:** live lists at `#/todos`, stored in `desk/todos/todos.json` (not shown as a note). Tick, edit, re-date, delete and add in the UI; filter by list. Each todo links itself to notes, repos and tickets by what its text mentions (`SKY-123`, a repo name, a note name) plus explicit `refs`, and each note's Connections panel lists its open todos. Jobs and bots add todos safely (file lock, atomic write) with `python3 site/todos.py add "text" --day 2026-12-12 --list slack --ref brain/st-tech/index --url <link> --source slack`, or `POST /api/todos`.
- **Automations:** `#/automations` lists everything that runs for you (session crons, the server, scripts, planned bots) from `desk/automations/automations.json`. Claude's crons are session-only and invisible to the server, so Claude keeps that file in sync on every change; each morning run stamps its own last-run line.
- **Static fallback:** `python3 site/build.py` writes `data.js` so `index.html` also opens from `file://` (no live updates, no non-text previews beyond relative files).
- Files: `scan.py` (scan + connections), `server.py`, `app.js`, `style.css`, `index.html`, `vendor/marked.min.js` (MIT, vendored).
