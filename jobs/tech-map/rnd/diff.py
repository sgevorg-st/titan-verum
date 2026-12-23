#!/usr/bin/env python3
"""R&D map, deterministic step (no LLM).

Compares this week's facts (jobs/tech-map/rnd/facts/*.json) with last week's
(~/.titan-verum/state/rnd-map/prev/*.json), then:
  - writes jobs/tech-map/rnd/facts/changes.json (what moved; read by the pages step)
  - writes ~/.titan-verum/state/rnd-map/brief.md (for the morning brief)
  - re-renders the <!-- rnd:auto:<name> --> blocks in brain/st-rnd/*.md
  - merges this run's source checks (jobs/tech-map/rnd/run/*_check.json) into sources.json
    and renders every page's Sources from it (live first, then newest first; gone ones struck through)

Usage: diff.py [--slack-failed] [--dashboard-stale] [--checked]
       diff.py --sources-only        validate sources.json and re-render only the Sources blocks (exit 2 if invalid)
       diff.py --checks slack|other  print the sources to check, as JSON, for the prompts
"""
import hashlib, json, os, re, sys
from datetime import date

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
FACTS = os.path.join(ROOT, "jobs/tech-map/rnd/facts")
STATE = os.path.expanduser("~/.titan-verum/state/rnd-map")
PREV = os.path.join(STATE, "prev")
PAGES = os.path.join(ROOT, "brain/st-rnd")
TRACKER = "https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ"
JIRA = "https://servicetitan.atlassian.net/browse/"
SLACK = {"C0C6G940DPE": "#rnd_q4_agent_os_company_brain", "C0CLLMK9MH6": "#rnd_q4_all_big_bets"}
SOURCES = os.path.join(ROOT, "jobs/tech-map/rnd/sources.json")
RUN = os.path.join(ROOT, "jobs/tech-map/rnd/run")
PAGE_NAMES = {"structure": "structure", "rhythm": "rhythm", "calendar": "calendar", "agentos-why": "why AgentOS"}
GROUPS = [("rnd", "How R&D runs"), ("agentos", "Why AgentOS")]
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def load(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def key(item):
    if item.get("id"):
        return str(item["id"])
    raw = "|".join(str(item.get(k) or "") for k in ("initiative", "type", "raised")) + "|" + (item.get("summary") or "")[:80]
    return hashlib.sha1(raw.encode()).hexdigest()[:12]


def cell(s, n=160):
    s = re.sub(r"\s+", " ", str(s or "")).replace("|", "/").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def diff_exec(prev, new):
    p = {key(i): i for i in prev.get("exec_feedback", {}).get("items", [])}
    n = {key(i): i for i in new.get("exec_feedback", {}).get("items", [])}
    added = [i for k, i in n.items() if k not in p]
    closed = [i for k, i in n.items() if k in p and p[k].get("status") == "open" and i.get("status") == "closed"]
    reopened = [i for k, i in n.items() if k in p and p[k].get("status") == "closed" and i.get("status") == "open"]
    gone = [i for k, i in p.items() if k not in n]
    return {"new": added, "closed": closed, "reopened": reopened, "gone": gone}


def diff_milestones(prev, new):
    p = {m.get("name"): m for m in prev.get("milestones", {}).get("items", [])}
    n = {m.get("name"): m for m in new.get("milestones", {}).get("items", [])}
    moved = [{"name": k, "was": p[k].get("date"), "now": m.get("date")} for k, m in n.items() if k in p and p[k].get("date") != m.get("date")]
    return {"new": [m for k, m in n.items() if k not in p], "removed": [m for k, m in p.items() if k not in n], "moved": moved}


def render_exec(d):
    ef = d.get("exec_feedback", {})
    items = [i for i in ef.get("items", []) if i.get("status") == "open"]
    closed = [i for i in ef.get("items", []) if i.get("status") == "closed"]
    by = {}
    for i in items:
        by[i.get("initiative") or "bet-level"] = by.get(i.get("initiative") or "bet-level", 0) + 1
    counts = " · ".join(f"{k}: {v}" for k, v in sorted(by.items()))
    out = [f"**Open exec feedback on the AgentOS bet** · {len(items)} open, {len(closed)} closed · {counts} · "
           f"tracker `exec_feedback` v{ef.get('doc_version')} ({(ef.get('updated_at') or '')[:10]}) · `read` · [tracker]({TRACKER})", "",
           "| Raised | Initiative | Type | Who | Item | Why still open |", "|---|---|---|---|---|---|"]
    for i in sorted(items, key=lambda x: (x.get("raised") or ""), reverse=True):
        ini = i.get("initiative")
        ini_cell = f"[{ini}]({JIRA}{ini})" if ini else "bet-level"
        out.append(f"| {i.get('raised') or ''} | {ini_cell} | {cell(i.get('type'), 10)} | {cell(i.get('who'), 30)} | {cell(i.get('summary'))} | {cell(i.get('status_note'), 100)} |")
    return "\n".join(out)


def render_milestones(d):
    ms = d.get("milestones", {})
    items = ms.get("items", [])
    notes = any(m.get("note") for m in items)
    out = [f"**Milestones** · tracker `milestones` v{ms.get('doc_version')} ({(ms.get('updated_at') or '')[:10]}) · `read` · [tracker]({TRACKER})", "",
           "| Date | Milestone |" + (" Note |" if notes else ""), "|---|---|" + ("---|" if notes else "")]
    for m in items:
        out.append(f"| {cell(m.get('date'), 30)} | {cell(m.get('name'), 200)} |" + (f" {cell(m.get('note'), 120)} |" if notes else ""))
    return "\n".join(out)


def render_recaps(s):
    ch = {c.get("id"): c for c in s.get("channels", [])}
    since = (s.get("since_date") or "")
    lines = ["## Latest from the channels", ""]
    parts = []
    for cid, name in SLACK.items():
        c = ch.get(cid, {})
        np_, nt = len(c.get("posts", [])), len(c.get("threads", []))
        parts.append(f"{np_} new post{'s' * (np_ != 1)} and {nt} busy thread{'s' * (nt != 1)} in {name}")
    lines += [f"**In short:** since {since}: " + "; ".join(parts) + ". Refreshed by the weekly job.", "",
              "<details><summary>Why / how</summary>", ""]
    for cid, name in SLACK.items():
        c = ch.get(cid, {})
        lines.append(f"**[{name}](https://servicetitan.slack.com/archives/{cid})** `read`")
        for p in c.get("posts", []):
            lines.append(f"- {p.get('date')} · {cell(p.get('author'), 40)}: [{cell(p.get('text'), 140)}]({p.get('permalink')}) · {p.get('replies') or 0} replies")
        for t in c.get("threads", []):
            lines.append(f"- thread {t.get('date')} · {cell(t.get('author'), 40)}: [{cell(t.get('first_line'), 100)}]({t.get('permalink')}) · {t.get('new_replies') or 0} new of {t.get('replies') or 0} · {cell(t.get('gist'), 200)}")
        if not c.get("posts") and not c.get("threads"):
            lines.append("- nothing new")
        lines.append("")
    lines.append("</details>")
    return "\n".join(lines)


def put_block(page, name, body):
    path = os.path.join(PAGES, page)
    s = open(path).read()
    pat = re.compile(rf"(<!-- rnd:auto:{name} -->\n).*?(<!-- /rnd:auto:{name} -->)", re.S)
    if not pat.search(s):
        print(f"no block {name} in {page}", file=sys.stderr)
        return False
    new = pat.sub(lambda m: m.group(1) + body + "\n" + m.group(2), s)
    if new != s:
        open(path, "w").write(new)
    return True


# ---------- sources ----------

def short_date(iso):
    try:
        _, m, d = iso[:10].split("-")
        return f"{MON[int(m) - 1]} {int(d)}"
    except (AttributeError, ValueError, IndexError):
        return iso or "—"


def validate_sources(data):
    errs, ids = [], set()
    for s in data.get("sources", []):
        sid = s.get("id")
        if not sid or sid in ids:
            errs.append(f"bad or duplicate id {sid}")
        ids.add(sid)
        if s.get("group") not in dict(GROUPS):
            errs.append(f"{sid}: group must be rnd or agentos")
        if not s.get("title") or not str(s.get("url", "")).startswith("http"):
            errs.append(f"{sid}: needs title and an http url")
        if s.get("date") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(s["date"])):
            errs.append(f"{sid}: date must be YYYY-MM-DD or null")
        if not set(s.get("backs") or []) <= set(PAGE_NAMES):
            errs.append(f"{sid}: backs must be among {sorted(PAGE_NAMES)}")
        if s.get("status", "ok") not in ("ok", "gone", "unreadable"):
            errs.append(f"{sid}: status must be ok, gone or unreadable")
    if not data.get("sources"):
        errs.append("no sources")
    return errs


def save_sources(data):
    body = ",\n".join("  " + json.dumps(s, ensure_ascii=False) for s in data["sources"])
    with open(SOURCES, "w") as f:
        f.write('{\n "about": ' + json.dumps(data.get("about", ""), ensure_ascii=False) + ',\n "sources": [\n' + body + "\n ]\n}\n")


def ordered(srcs):
    """live first (file order), then newest first (stable), then undated"""
    live = [s for s in srcs if s.get("live")]
    dated = sorted([s for s in srcs if not s.get("live") and s.get("date")], key=lambda s: s["date"], reverse=True)
    return live + dated + [s for s in srcs if not s.get("live") and not s.get("date")]


def fill(text, ctx):
    try:
        return str(text or "").format(**ctx)
    except (KeyError, IndexError, ValueError):
        return str(text or "")


def label(s, ctx):
    return fill(s.get("date_label") or (short_date(s["date"]) if s.get("date") else "—"), ctx)


def src_link(s):
    link = f"[{cell(s['title'], 120)}]({s['url']})"
    return f"~~{link}~~" if s.get("status") == "gone" else link


def src_status(s):
    when = f" (checked {s['checked']})" if s.get("checked") else ""
    return {"gone": f" · **gone**{when}", "unreadable": f" · not readable with our access{when}"}.get(s.get("status"), "")


def render_index_sources(data, ctx):
    out = []
    for g, title in GROUPS:
        out += [f"### {title}", "", "| Date | Source | Owner | Holds | Backs |", "|---|---|---|---|---|"]
        for s in ordered([x for x in data["sources"] if x.get("group") == g]):
            backs = " · ".join(f"[{PAGE_NAMES[b]}](#/brain/st-rnd/{b})" for b in s.get("backs") or []) or "—"
            out.append(f"| {label(s, ctx)} | {src_link(s)}{src_status(s)} | {cell(s.get('owner'), 60)} | {cell(fill(s.get('holds'), ctx), 200)} | {backs} |")
        out.append("")
    return "\n".join(out).rstrip()


def render_page_sources(data, page, ctx):
    out = []
    for s in ordered([x for x in data["sources"] if page in (x.get("backs") or [])]):
        note = (s.get("notes") or {}).get(page)
        out.append(f"- **{label(s, ctx)}** · {src_link(s)}" + (f": {note}" if note else "") + src_status(s))
    return "\n".join(out)


def source_ctx(dash):
    ef = dash.get("exec_feedback", {})
    return {"tracker_date": short_date(ef.get("updated_at") or ""),
            "fy27_949_open": sum(1 for i in ef.get("items", []) if i.get("initiative") == "FY27-949" and i.get("status") == "open")}


def render_sources(data, dash):
    ctx = source_ctx(dash)
    put_block("index.md", "sources", render_index_sources(data, ctx))
    for page in PAGE_NAMES:
        put_block(f"{page}.md", "sources", render_page_sources(data, page, ctx))


def merge_checks(data, today):
    """fold this run's checks into sources.json; report what changed"""
    res = {}
    for f in ("sources_check.json", "artifacts_check.json"):
        for r in load(os.path.join(RUN, f), {}).get("results", []):
            res[r.get("id")] = r
    out = {"checked": 0, "gone": [], "back": [], "unreadable": [], "edited": [], "failed": []}
    for s in data["sources"]:
        r = res.get(s["id"])
        if not r:
            continue
        ref = {"id": s["id"], "title": s["title"], "url": s["url"], "backs": s.get("backs") or [], "note": r.get("note")}
        st = r.get("status")
        if st not in ("ok", "gone", "unreadable"):
            out["failed"].append(ref)
            continue
        out["checked"] += 1
        was = s.get("status", "ok")
        if s.get("kind") == "gdoc" and st == "gone":
            # Drive says "not found" both for deleted files and for files we can't open
            if was == "unreadable":
                st = "unreadable"
            else:
                ref["note"] = "Drive: not found (deleted, or our access was removed)"
        if st != was:
            out["gone" if st == "gone" else "unreadable" if st == "unreadable" else "back"].append(ref)
        v = r.get("version")
        if st == "ok" and v and s.get("seen_version") and v != s["seen_version"] and s["id"] != "tracker":
            out["edited"].append(dict(ref, was=s["seen_version"], now=v))
        if v:
            s["seen_version"] = v
        s["status"], s["checked"] = st, today
    return out


def checks_for(data, which):
    kinds = {"slack": ("slack", "slack-channel"), "other": ("artifact", "gdoc")}[which]
    return [{"id": s["id"], "kind": s["kind"], "url": s["url"]} for s in data["sources"] if s.get("kind") in kinds]


def main():
    if "--checks" in sys.argv:
        print(json.dumps(checks_for(load(SOURCES, {"sources": []}), sys.argv[sys.argv.index("--checks") + 1]), indent=1))
        return
    if "--sources-only" in sys.argv:
        data = load(SOURCES, {})
        errs = validate_sources(data)
        if errs:
            print("sources.json invalid: " + "; ".join(errs), file=sys.stderr)
            sys.exit(2)
        render_sources(data, load(os.path.join(FACTS, "dashboard.json"), {}))
        print(f"sources: {len(data['sources'])} rendered")
        return
    slack_failed = "--slack-failed" in sys.argv
    dash_stale = "--dashboard-stale" in sys.argv
    today = date.today().isoformat()
    new_d = load(os.path.join(FACTS, "dashboard.json"), {})
    new_s = load(os.path.join(FACTS, "slack.json"), {})
    prev_d = load(os.path.join(PREV, "dashboard.json"), None)
    first = prev_d is None
    prev_d = prev_d or {}
    ts = new_s.get("since_ts")
    if ts:
        try:
            new_s["since_date"] = date.fromtimestamp(float(ts)).isoformat()
        except ValueError:
            pass

    ex = diff_exec(prev_d, new_d)
    ms = diff_milestones(prev_d, new_d)
    posts = sum(len(c.get("posts", [])) for c in new_s.get("channels", []))
    threads = [dict(t, channel=SLACK.get(c.get("id"), c.get("id"))) for c in new_s.get("channels", []) for t in c.get("threads", [])]
    if first:  # baseline: nothing "moved" yet, but the slack items still count
        ex = {"new": [], "closed": [], "reopened": [], "gone": []}
        ms = {"new": [], "removed": [], "moved": []}
    moved = any(ex[k] for k in ex) or any(ms[k] for k in ms)
    srcdata = load(SOURCES, {})
    if validate_sources(srcdata):
        print("sources.json invalid: " + "; ".join(validate_sources(srcdata)), file=sys.stderr)
        sys.exit(2)
    sc = merge_checks(srcdata, today)
    save_sources(srcdata)
    changes = {"run_date": today, "first_run": first, "slack_failed": slack_failed, "dashboard_stale": dash_stale,
               "dashboard_as_of": (new_d.get("exec_feedback", {}).get("updated_at") or "")[:10] or None,
               "exec_feedback": ex, "milestones": ms,
               "slack": {"since": new_s.get("since_date"), "new_posts": [dict(p, channel=SLACK.get(c.get("id"))) for c in new_s.get("channels", []) for p in c.get("posts", [])],
                         "busy_threads": threads},
               "sources": sc,
               "errors": [e for e in (new_d.get("error"), new_s.get("error")) if e],
               "prose_review": moved or bool(sc["gone"] or sc["edited"] or sc["back"]) or (not slack_failed and (posts > 0 or bool(threads)))}
    with open(os.path.join(FACTS, "changes.json"), "w") as f:
        json.dump(changes, f, indent=1, ensure_ascii=False)

    if new_d.get("exec_feedback", {}).get("items"):
        put_block("agentos-why.md", "exec-feedback", render_exec(new_d))
    if new_d.get("milestones", {}).get("items"):
        put_block("calendar.md", "milestones", render_milestones(new_d))
    if not slack_failed and new_s.get("channels"):
        put_block("rhythm.md", "recaps", render_recaps(new_s))
    render_sources(srcdata, new_d)
    if "--checked" in sys.argv:  # a full run read the sources: every page was checked today
        for page in ["index"] + list(PAGE_NAMES):
            p = os.path.join(PAGES, f"{page}.md")
            s = open(p).read()
            n = re.sub(r"Last checked: \d{4}-\d{2}-\d{2}", f"Last checked: {today}", s, count=1)
            if n != s:
                open(p, "w").write(n)

    # brief: short bullets, links, no opinions
    ef = new_d.get("exec_feedback", {}).get("items", [])
    open_n = sum(1 for i in ef if i.get("status") == "open")
    b = [f"R&D map ([brain/st-rnd](#/brain/st-rnd/index)), week to {today}:"]
    if slack_failed:
        b.append("- Slack read failed; kept last week's Slack facts. See ~/.titan-verum/logs/rnd-map-*.log.")
    if dash_stale:
        b.append(f"- Tracker not refreshed (its step did not finish; see the log): exec feedback and milestones as of {changes['dashboard_as_of'] or 'never'}.")
    if first:
        b.append(f"- First run: baseline taken ({len(ef)} AgentOS exec items, {open_n} open; {len(new_d.get('milestones', {}).get('items', []))} milestones).")
    for i in ex["new"]:
        b.append(f"- New exec {i.get('type')} on {i.get('initiative') or 'the bet'} ({i.get('raised')}, {i.get('who')}): {cell(i.get('summary'), 140)}")
    for i in ex["closed"]:
        b.append(f"- Closed exec item on {i.get('initiative') or 'the bet'}: {cell(i.get('summary'), 100)} ({cell(i.get('status_note'), 80)})")
    for i in ex["reopened"]:
        b.append(f"- Reopened exec item on {i.get('initiative') or 'the bet'}: {cell(i.get('summary'), 120)}")
    for m in ms["moved"]:
        b.append(f"- Milestone moved: {m['name']}: {m['was']} → {m['now']}")
    for m in ms["new"]:
        b.append(f"- New milestone: {m.get('name')} ({m.get('date')})")
    for m in ms["removed"]:
        b.append(f"- Milestone removed: {m.get('name')}")
    if not slack_failed:
        b.append(f"- Exec feedback on the bet: {open_n} open. Slack: {posts} new posts, {len(threads)} busy threads.")
        for t in threads[:5]:
            b.append(f"  - [{cell(t.get('first_line'), 80)}]({t.get('permalink')}) ({t.get('channel')}): {cell(t.get('gist'), 140)}")
    for s in sc["gone"]:
        b.append(f"- Source gone: [{cell(s['title'], 80)}]({s['url']}) (backs {', '.join(s['backs']) or 'nothing'}). Marked in Sources.")
    for s in sc["unreadable"]:
        b.append(f"- Source no longer readable: [{cell(s['title'], 80)}]({s['url']}).")
    for s in sc["back"]:
        b.append(f"- Source readable again: [{cell(s['title'], 80)}]({s['url']}).")
    for s in sc["edited"]:
        b.append(f"- Source edited since last check: [{cell(s['title'], 80)}]({s['url']}).")
    if sc["failed"]:
        b.append(f"- Source check failed for {len(sc['failed'])}: " + ", ".join(cell(s['title'], 40) for s in sc["failed"][:6]) + ". Kept their last status.")
    if not sc["checked"] and not sc["failed"]:
        b.append("- Sources not checked this run.")
    for e in changes["errors"]:
        b.append(f"- Source error: {cell(e, 140)}")
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, "brief.md"), "w") as f:
        f.write("\n".join(b) + "\n")
    print(f"diff: first={first} new={len(ex['new'])} closed={len(ex['closed'])} milestones_moved={len(ms['moved'])} posts={posts} threads={len(threads)} prose_review={changes['prose_review']}")


if __name__ == "__main__":
    main()
