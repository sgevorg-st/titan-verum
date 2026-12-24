"""Scans the content roots and computes docs + connections. Shared by server.py and build.py.

Content roots (relative to the repo root): brain/ (company knowledge), desk/ (your working surface) and fleet/ (agent fleet, when present), recursive.
Nothing here writes to disk.
"""
import re, time
from pathlib import Path

SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
CONTENT_DIRS = ["brain", "desk", "fleet"]
CONTENT_FILES = []
# agent definitions, read-only, so each fleet page can show its own prompt (the only dotfiles served)
DEF_GLOBS = []  # e.g. ".claude/skills/<agent>/SKILL.md", ".claude/agents/<agent>-*.md"


def def_files():
    return {p.relative_to(ROOT).as_posix() for g in DEF_GLOBS for p in ROOT.glob(g) if p.is_file()}
TODO_FILE = "desk/todos/todos.json"
AUTO_FILE = "desk/automations/automations.json"
SUGG_FILE = "desk/todos/suggestions.json"
DISM_FILE = "desk/todos/dismissed.json"
GRAPH_FILE = "brain/st-product/graph.json"  # served by /api/graph, drawn by the Map page
HIDDEN = {TODO_FILE, AUTO_FILE, SUGG_FILE, DISM_FILE, GRAPH_FILE}
SKIP_NAMES = {"state", "__pycache__", "node_modules", ".git", ".DS_Store"}
MAX_TEXT = 1_000_000

TEXT_EXT = {".md": "md", ".txt": "text", ".log": "text", ".json": "code", ".yaml": "code", ".yml": "code",
            ".toml": "code", ".sh": "code", ".py": "code", ".ts": "code", ".tsx": "code", ".js": "code",
            ".mjs": "code", ".sql": "code", ".puml": "code", ".env": "code", ".ini": "code", ".csv": "csv"}
IMG_EXT = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
TICKET = re.compile(r"\b(?:SKY|IUM|FY27|ROUT|DP|AC|DIS|PT|TM)-\d+\b")


def kind_of(p):
    e = p.suffix.lower()
    if e in TEXT_EXT:
        return TEXT_EXT[e]
    if e in IMG_EXT:
        return "image"
    if e == ".pdf":
        return "pdf"
    if e in (".html", ".htm"):
        return "html"
    return "file"


def files():
    out = []
    for d in CONTENT_DIRS:
        base = ROOT / d
        if not base.exists():
            continue
        for p in sorted(base.rglob("*")):
            rel = p.relative_to(ROOT)
            if p.is_dir() or any(part in SKIP_NAMES or part.startswith(".") for part in rel.parts):
                continue
            if rel.as_posix() in HIDDEN:
                continue
            out.append(p)
    for f in CONTENT_FILES:
        if (ROOT / f).exists():
            out.append(ROOT / f)
    out += [ROOT / f for f in sorted(def_files())]
    return out


def allowed(rel):
    """True if `rel` (posix, relative to ROOT) is inside the content roots and not hidden/skipped."""
    parts = Path(rel).parts
    if rel in def_files():
        return True
    if rel in HIDDEN or not parts or any(x in SKIP_NAMES or x.startswith(".") or x == ".." for x in parts):
        return False
    return rel in CONTENT_FILES or parts[0] in CONTENT_DIRS


def fingerprint():
    h = []
    for p in files():
        try:
            s = p.stat()
            h.append((str(p), s.st_mtime_ns, s.st_size))
        except OSError:
            pass
    for f in HIDDEN:
        try:
            st = (ROOT / f).stat()
            h.append((f, st.st_mtime_ns, st.st_size))
        except OSError:
            pass
    return hash(tuple(h))


def parse_repos():
    out = []
    f = ROOT / "repos.md"
    if not f.exists():
        return out
    for line in f.read_text(errors="replace").splitlines():
        m = re.match(r"^\|\s*servicetitan/(\S+)\s*\|\s*(\S+)\s*\|\s*(.*?)\s*\|\s*([A-Z])\s+(.*?)\s*\|$", line)
        if m:
            out.append({"name": m[1], "role": m[3], "cluster": m[4], "clusterName": m[5]})
    return out


def scan():
    docs = []
    for p in files():
        rel = p.relative_to(ROOT).as_posix()
        k = kind_of(p)
        st = p.stat()
        did = rel[:-3] if k == "md" else rel
        text = ""
        if k in ("md", "text", "code", "csv") and st.st_size <= MAX_TEXT:
            text = p.read_text(errors="replace")
        title = p.name
        if k == "md":
            m = re.search(r"^#\s+(.+)$", text, re.M)
            title = m.group(1).strip() if m else p.stem
        docs.append({"id": did, "path": rel, "title": title, "kind": k, "md": text, "size": st.st_size,
                     "mtime": int(st.st_mtime)})
    by_id = {d["id"]: d for d in docs}

    def resolve(target):
        t = target.strip().lstrip("./")
        t = t[:-3] if t.endswith(".md") else t
        for cand in (t, "brain/" + t, "desk/" + t, "fleet/" + t):
            if cand in by_id:
                return cand
        hits = [i for i in by_id if i == t or i.endswith("/" + t)]
        return hits[0] if len(hits) == 1 else None

    def wiki(m):
        tgt, _, label = m[1].partition("|")
        rid = resolve(tgt)
        label = label or (by_id[rid]["title"] if rid else tgt)
        return f"[{label}](#/{rid})" if rid else label

    def mdlink(m):
        if m[2].startswith(("http", "#")):
            return m[0]
        rid = resolve(m[2].split("#")[0])
        return f"[{m[1]}](#/{rid})" if rid else m[0]

    for d in docs:
        if d["kind"] == "md":
            d["md"] = re.sub(r"\[\[([^\]]+)\]\]", wiki, d["md"])
            d["md"] = re.sub(r"\[([^\]]+)\]\(([^)\s]+\.md[^)\s]*)\)", mdlink, d["md"])

    repos = parse_repos()
    edges = set()
    for d in docs:
        text = d["md"]
        d["tickets"] = sorted(set(TICKET.findall(text)), key=lambda s: (s.split("-")[0], int(s.split("-")[1])))
        d["repos"] = [r["name"] for r in repos
                      if re.search(rf"(?<![\w/-]){re.escape(r['name'])}(?![\w-])", text)
                      or re.search(rf"servicetitan/{re.escape(r['name'])}(?![\w-])", text)]
        for o in docs:
            if o["id"] == d["id"] or not text:
                continue
            base = o["path"].split("/")[-1]
            stem = o["id"].split("/")[-1]
            pats = [f"(#/{o['id']})", o["path"], base]
            if o["kind"] == "md" and stem not in ("tasks", "repos") and re.search(rf"(?<![\w-]){re.escape(stem)}(?![\w-])", text):
                pats.append(stem)
            if any(x in text for x in pats):
                edges.add((d["id"], o["id"]))
    for d in docs:
        d["links"] = sorted(b for a, b in edges if a == d["id"])
        d["backlinks"] = sorted(a for a, b in edges if b == d["id"])
    for d in docs:
        d["related"] = sorted(
            {o["id"] for o in docs if o["id"] != d["id"] and o["id"] not in d["links"] and o["id"] not in d["backlinks"]
             and (set(o["tickets"]) & set(d["tickets"]) or set(o["repos"]) & set(d["repos"]))})
    todos = connect_todos(docs, repos)
    return {"built": time.strftime("%Y-%m-%d %H:%M:%S"), "docs": docs, "repos": repos, "todos": todos, "suggestions": load_suggestions(), "automations": load_automations(), "me": load_me()}


def load_suggestions():
    import json
    try:
        return json.loads((ROOT / SUGG_FILE).read_text()).get("suggestions", [])
    except (FileNotFoundError, ValueError):
        return []


def load_me():
    import json
    for name in ("config/me.json", "config/me.example.json"):
        try:
            me = json.loads((ROOT / name).read_text())
            return {"first": me.get("first", "") if name.endswith("me.json") else ""}
        except (FileNotFoundError, ValueError):
            continue
    return {"first": ""}


def load_automations():
    import json
    try:
        return json.loads((ROOT / AUTO_FILE).read_text())
    except (FileNotFoundError, ValueError):
        return {"updated": None, "automations": []}


def connect_todos(docs, repos):
    """Loads the todo store and links each todo to docs, repos and tickets (and docs back to todos)."""
    import json
    try:
        todos = json.loads((ROOT / TODO_FILE).read_text()).get("todos", [])
    except (FileNotFoundError, ValueError):
        todos = []
    ids = {d["id"] for d in docs}
    for t in todos:
        text = t.get("text", "") + " " + t.get("notes", "")
        t["tickets"] = sorted(set(TICKET.findall(text)))
        t["repos"] = [r["name"] for r in repos if re.search(rf"(?<![\w/-]){re.escape(r['name'])}(?![\w-])", text)]
        linked = {r for r in t.get("refs", []) if r in ids}
        for d in docs:
            stem = d["id"].split("/")[-1]
            if d["path"] in text \
               or (d["kind"] == "md" and len(stem) > 6 and stem not in ("tasks", "repos") and stem in text):
                linked.add(d["id"])
        t["docs"] = sorted(linked)
    for d in docs:
        d["todos"] = [t["id"] for t in todos if d["id"] in t["docs"]]
    return todos
