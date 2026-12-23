#!/usr/bin/env python3
"""R&D map, deterministic step (no LLM).

Compares this week's facts (jobs/tech-map/rnd/facts/*.json) with last week's
(~/.titan-verum/state/rnd-map/prev/*.json), then:
  - writes jobs/tech-map/rnd/facts/changes.json (what moved; read by the pages step)
  - writes ~/.titan-verum/state/rnd-map/brief.md (for the morning brief)
  - re-renders the <!-- rnd:auto:<name> --> blocks in brain/st-rnd/*.md

Usage: diff.py [--slack-failed] [--dashboard-stale]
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


def main():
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
    changes = {"run_date": today, "first_run": first, "slack_failed": slack_failed, "dashboard_stale": dash_stale,
               "dashboard_as_of": (new_d.get("exec_feedback", {}).get("updated_at") or "")[:10] or None,
               "exec_feedback": ex, "milestones": ms,
               "slack": {"since": new_s.get("since_date"), "new_posts": [dict(p, channel=SLACK.get(c.get("id"))) for c in new_s.get("channels", []) for p in c.get("posts", [])],
                         "busy_threads": threads},
               "errors": [e for e in (new_d.get("error"), new_s.get("error")) if e],
               "prose_review": moved or (not slack_failed and (posts > 0 or bool(threads)))}
    with open(os.path.join(FACTS, "changes.json"), "w") as f:
        json.dump(changes, f, indent=1, ensure_ascii=False)

    if new_d.get("exec_feedback", {}).get("items"):
        put_block("agentos-why.md", "exec-feedback", render_exec(new_d))
    if new_d.get("milestones", {}).get("items"):
        put_block("calendar.md", "milestones", render_milestones(new_d))
    if not slack_failed and new_s.get("channels"):
        put_block("rhythm.md", "recaps", render_recaps(new_s))

    # brief: short bullets, links, no opinions
    ef = new_d.get("exec_feedback", {}).get("items", [])
    open_n = sum(1 for i in ef if i.get("status") == "open")
    b = [f"R&D map ([brain/st-rnd](#/brain/st-rnd/index)), week to {today}:"]
    if slack_failed:
        b.append("- Slack read failed; kept last week's Slack facts. See ~/.titan-verum/logs/rnd-map-*.log.")
    if dash_stale:
        b.append(f"- Tracker not refreshed (no artifact tools in headless runs): exec feedback and milestones as of {changes['dashboard_as_of'] or 'never'}.")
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
    for e in changes["errors"]:
        b.append(f"- Source error: {cell(e, 140)}")
    os.makedirs(STATE, exist_ok=True)
    with open(os.path.join(STATE, "brief.md"), "w") as f:
        f.write("\n".join(b) + "\n")
    print(f"diff: first={first} new={len(ex['new'])} closed={len(ex['closed'])} milestones_moved={len(ms['moved'])} posts={posts} threads={len(threads)} prose_review={changes['prose_review']}")


if __name__ == "__main__":
    main()
