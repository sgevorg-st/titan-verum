#!/usr/bin/env python3
"""Todo store: desk/todos/todos.json, shared by the site server, jobs and the CLI.

Every write takes a file lock and replaces the file atomically, so the site UI,
the morning check and future Slack-capture jobs can all write at the same time.

CLI (what a bot or a script uses):
  python3 site/todos.py add "text" [--day YYYY-MM-DD] [--list NAME] [--ref DOC_ID]... [--url URL] [--source TYPE]
  python3 site/todos.py list [--open] [--list NAME]
  python3 site/todos.py done ID_OR_PREFIX
"""
import argparse, fcntl, json, os, tempfile, time, uuid
from contextlib import contextmanager
from pathlib import Path

import scan

FILE = scan.ROOT / "desk" / "todos" / "todos.json"
LOCK = FILE.parent / ".todos.lock"
EDITABLE = {"text", "day", "done", "cancelled", "list", "notes", "refs", "source", "bucket"}  # "parent" is set only at creation
BUCKETS = ("work", "direction")


def _worker_window():
    """Name of the tmux tab we run in, if it isn't the hub tab (config/me.json "hub_tab"). Workers may not change todos.
    Same rule as jobs/hooks/thread.sh."""
    pane = os.environ.get("TMUX_PANE")
    if not pane:
        return None  # site server, launchd jobs, plain terminal
    import shutil, subprocess, sys
    tmux = shutil.which("tmux") or next((p for p in ("/opt/homebrew/bin/tmux", "/usr/local/bin/tmux") if os.path.exists(p)), None)
    if not tmux:
        return None
    try:
        win = subprocess.run([tmux, "display", "-p", "-t", pane, "#W"],
                             capture_output=True, text=True, timeout=3).stdout.strip()
        sys.path.insert(0, str(scan.ROOT / "jobs" / "lib"))
        import me
        hub = me.load().get("hub_tab") or "hub"
    except Exception:
        return None
    return None if win in (hub, "") else win


@contextmanager
def _locked():
    w = _worker_window()
    if w:
        raise SystemExit(f"Blocked: thread '{w}' can't change todos. Only the hub does, after the owner says so. Put it under 'For the hub' in your page.")
    FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK, "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def load():
    try:
        return json.loads(FILE.read_text()).get("todos", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _write(todos):
    fd, tmp = tempfile.mkstemp(dir=FILE.parent, prefix=".todos-", suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump({"todos": todos}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, FILE)


def add(text, day=None, list="inbox", refs=None, source=None, notes="", done=False, id=None, bucket="work", parent=None):
    text = (text or "").strip()
    if not text:
        raise ValueError("empty text")
    if len(text) > 80:
        import sys
        print(f"warning: title is {len(text)} chars; keep titles short and put detail in notes", file=sys.stderr)
    t = {"id": id or uuid.uuid4().hex[:8], "text": text, "day": day or None, "done": bool(done),
         "bucket": bucket if bucket in BUCKETS else "work",
         "list": (list or "inbox").strip() or "inbox", "refs": refs or [], "notes": notes,
         "source": source or {"type": "manual"}, "created": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with _locked():
        todos = load()
        if any(x["id"] == t["id"] for x in todos):
            raise ValueError("duplicate id")
        if parent:  # sub-todo: one level deep, inherits bucket and list from its parent, has no day of its own
            p = next((x for x in todos if x["id"] == parent), None)
            if not p:
                raise ValueError("no such parent")
            if p.get("parent"):
                raise ValueError("sub-todos go one level deep")
            t.update(parent=parent, bucket=p.get("bucket", "work"), list=p["list"], day=None)
        todos.append(t)
        _write(todos)
    return t


def update(tid, **fields):
    with _locked():
        todos = load()
        for t in todos:
            if t["id"] == tid:
                for k, v in fields.items():
                    if k == "bucket" and v not in BUCKETS:
                        raise ValueError("bad bucket")
                    if k in EDITABLE:
                        t[k] = v
                for k in ("bucket", "list"):  # a parent's bucket/list carries over to its sub-todos
                    if k in fields and not t.get("parent"):
                        for c in todos:
                            if c.get("parent") == tid:
                                c[k] = t[k]
                if "done" in fields and not fields["done"]:
                    t.pop("cancelled", None)  # reopening clears it
                if t.get("cancelled"):  # cancelled = closed without doing it: always done too
                    t["done"] = True
                if "done" in fields or "cancelled" in fields:
                    t["doneAt"] = time.strftime("%Y-%m-%dT%H:%M:%S") if t["done"] else None
                _write(todos)
                return t
    raise KeyError(tid)


def reorder(ids):
    """Manual order for one group of top-level todos: rank = position. Sub-todos follow their parent, so they are never ranked."""
    with _locked():
        todos = load()
        by = {t["id"]: t for t in todos}
        if not ids or any(i not in by or by[i].get("parent") for i in ids):
            raise ValueError("bad ids")
        for n, i in enumerate(ids):
            by[i]["rank"] = (n + 1) * 10
        _write(todos)
        return {"reordered": len(ids)}


SUGG = FILE.with_name("suggestions.json")


def _sload():
    try:
        return json.loads(SUGG.read_text()).get("suggestions", [])
    except (FileNotFoundError, ValueError):
        return []


def _swrite(items):
    tmp = SUGG.with_suffix(".tmp")
    with open(tmp, "w") as f:
        json.dump({"suggestions": items}, f, indent=1, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, SUGG)


DFILE = FILE.parent / "dismissed.json"


def _dload():
    try:
        return json.loads(DFILE.read_text()).get("dismissed", [])
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _dwrite(items):
    DFILE.write_text(json.dumps({"dismissed": items[-500:]}, indent=1, ensure_ascii=False))


def suggest(text, why="", bucket="work", list="inbox", url=None, source="monitor", day=None):
    """Queue a todo SUGGESTION. Nothing becomes a todo until the user approves it on the Do page."""
    text = (text or "").strip()
    if not text:
        raise ValueError("empty text")
    s = {"id": uuid.uuid4().hex[:8], "text": text, "why": (why or "").strip(), "bucket": bucket if bucket in BUCKETS else "work",
         "list": list or "inbox", "day": day, "source": {"type": source, "url": url} if url else {"type": source},
         "created": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with _locked():
        items = _sload()
        key = text.lower()
        urls = {u for u in (url,) if u}
        seen = [x for x in items] + [x for x in load() if not x.get("done")] + _dload()   # pending, open todos, and ones you dismissed before
        for x in seen:
            xu = (x.get("source") or {}).get("url")
            if x.get("text", "").lower() == key or (urls and xu in urls):
                return None  # already suggested, already on the list, or dismissed earlier: never nag twice
        items.append(s)
        _swrite(items)
    return s


def approve(sid):
    with _locked():
        items = _sload()
        s = next((x for x in items if x["id"] == sid), None)
        if not s:
            raise KeyError(sid)
        _swrite([x for x in items if x["id"] != sid])
    return add(s["text"], s.get("day"), s.get("list", "inbox"), source=s.get("source"), notes=s.get("why", ""), bucket=s.get("bucket", "work"))


def dismiss(sid):
    with _locked():
        items = _sload()
        gone = next((x for x in items if x["id"] == sid), None)
        if not gone:
            raise KeyError(sid)
        _swrite([x for x in items if x["id"] != sid])
        d = _dload()
        d.append({"text": gone["text"], "source": gone.get("source"), "dismissed": time.strftime("%Y-%m-%dT%H:%M:%S")})
        _dwrite(d)   # remember it, so a monitor does not suggest the same thing again


def delete(tid):
    with _locked():
        todos = load()
        rest = [t for t in todos if t["id"] != tid and t.get("parent") != tid]  # deleting a parent takes its sub-todos with it
        if len(rest) == len(todos):
            raise KeyError(tid)
        _write(rest)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add"); a.add_argument("text"); a.add_argument("--day"); a.add_argument("--list", default="inbox")
    a.add_argument("--parent"); a.add_argument("--ref", action="append", default=[]); a.add_argument("--url"); a.add_argument("--source", default="cli")
    l = sub.add_parser("list"); l.add_argument("--open", action="store_true"); l.add_argument("--list")
    d = sub.add_parser("done"); d.add_argument("id")
    c = sub.add_parser("cancel"); c.add_argument("id")  # closed without doing it
    g = sub.add_parser("suggest"); g.add_argument("text"); g.add_argument("--why", default=""); g.add_argument("--bucket", default="work")
    g.add_argument("--list", default="inbox"); g.add_argument("--url"); g.add_argument("--source", default="monitor")
    n = ap.parse_args()
    if n.cmd == "add":
        src = {"type": n.source}
        if n.url:
            src["url"] = n.url
        print(add(n.text, n.day, n.list, n.ref, src, parent=n.parent)["id"])
    elif n.cmd == "list":
        for t in load():
            if (not n.open or not t["done"]) and (not n.list or t["list"] == n.list):
                print(f"{t['id']:<9}{'[x]' if t['done'] else '[ ]'} {t.get('day') or '----------'} {t['list']:<10} {t['text']}")
    elif n.cmd == "suggest":
        s = suggest(n.text, n.why, n.bucket, n.list, n.url, n.source)
        print(s["id"] if s else "skipped: already suggested or on the list")
    else:
        m = [t for t in load() if t["id"].startswith(n.id)]
        if len(m) != 1:
            raise SystemExit(f"{len(m)} matches for {n.id}")
        if n.cmd == "cancel":
            update(m[0]["id"], cancelled=True, done=True)
        else:
            update(m[0]["id"], done=True)
        print(n.cmd, m[0]["id"])


if __name__ == "__main__":
    main()
