#!/usr/bin/env python3
"""Deterministic half of the tech-map routine. No LLM, only `gh api` reads.

  check.py --tier hot|daily|weekly   compare watched paths with what was last seen; write pending changes
  check.py --ack                     after the LLM step succeeded, accept the pending state
  check.py --status                  show what is watched and when it was last seen

hot = hot entries · daily = hot + daily · weekly = everything.
A file is compared by its blob sha, a dir by its listing (a registry: added/removed entries),
a search by the set of repos it matches. Unchanged = 1 API call, nothing else happens.
State and pending changes live in ~/.titan-verum/state/tech-map/ (outside the repo).
"""
import argparse, base64, hashlib, datetime, difflib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
WATCH = os.path.join(HERE, "watch.json")
SD = os.path.expanduser("~/.titan-verum/state/tech-map")
STATE, PENDING = os.path.join(SD, "state.json"), os.path.join(SD, "pending.json")
TIERS = {"hot": {"hot"}, "daily": {"hot", "daily"}, "weekly": {"hot", "daily", "weekly"}}
NOISE_LINE = re.compile(r"\$imagepolicy|^\s*tag:\s|^\s*image:\s*$|^\s*version:\s")
NOISE_COMMIT = re.compile(r"fluxcdbot|Automated image update", re.I)
SECRETISH = re.compile(r"(?i)(secret|password|passwd|token|apikey|api_key|clientid|client_id|_sid|sid\b|connectionstring|private)")


def gh(path, jq=None, raw=False):
    cmd = ["gh", "api", path] + (["--jq", jq] if jq else []) + (["-H", "Accept: application/vnd.github.raw"] if raw else [])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"gh api {path}: {r.stderr.strip()[:200]}")
    return r.stdout if (raw or jq) else json.loads(r.stdout or "null")


def key(e):
    return e.get("q") or e.get("api") or e.get("url") or f"{e['repo']}:{e['path']}"


def redact(text):
    out = []
    for ln in text.splitlines():
        m = re.match(r"^(\s*[-+ ]?\s*[\"']?[\w.:\-\[\]]+[\"']?\s*[:=]\s*)(.+)$", ln)
        out.append(m.group(1) + "<redacted>" if m and SECRETISH.search(m.group(1)) else ln)
    return "\n".join(out)


def snapshot(e, ref):
    """signature + detail of one watched item at ref."""
    kind = e.get("kind", "file")
    if kind == "search":
        names, page = set(), 1
        while True:
            items = gh(f"search/code?q={e['q'].replace(' ', '+')}&per_page=100&page={page}")["items"]
            names |= {i["repository"]["name"] for i in items}
            if len(items) < 100 or page >= 5:
                break
            page += 1
        return {"sig": "|".join(sorted(names)), "entries": sorted(names)}
    if kind == "api":  # repo settings (rulesets, environments): no history, compare with last seen
        text = gh(e["api"], jq=e["jq"]).strip()
        return {"sig": hashlib.sha256(text.encode()).hexdigest()[:16], "text": text}
    data = gh(f"repos/{ORG}/{e['repo']}/contents/{e['path']}?ref={ref}")
    if kind == "dir":
        ents = sorted(f"{x['name']}{'/' if x['type'] == 'dir' else ''}@{x['sha'][:10]}" for x in data)
        return {"sig": "|".join(ents), "entries": ents}
    return {"sig": data["sha"], "blob": data["sha"]}


def file_text(repo, blob):
    return base64.b64decode(gh(f"repos/{ORG}/{repo}/git/blobs/{blob}")["content"]).decode("utf-8", "replace")


def commit_date(repo, ref, cache={}):
    if (repo, ref) not in cache:
        cache[(repo, ref)] = gh(f"repos/{ORG}/{repo}/commits/{ref}", jq=".commit.committer.date").strip()
    return cache[(repo, ref)]


def why(e, old_ref, head):
    """commit titles that touched the path since the old ref: the 'why' for the brief."""
    since = commit_date(e["repo"], old_ref)
    out = gh(f"repos/{ORG}/{e['repo']}/commits?path={e['path']}&sha={head}&since={since}&per_page=10",
             jq='.[] | "\\(.sha[0:10]) \\(.commit.committer.date[0:10]) \\(.author.login // .commit.author.name): \\(.commit.message | split("\\n")[0])"')
    return [l for l in out.splitlines() if l and not l.startswith(old_ref[:10]) and not NOISE_COMMIT.search(l)]


def run(tier):
    w = json.load(open(WATCH))
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    heads, changes, nxt, errors = {}, [], {}, []
    for e in w["watch"]:
        if e["tier"] not in TIERS[tier] or e.get("kind") == "sheet":
            continue  # sheet: a signed-in Google Sheet, no gh access; listed in --status only
        k = key(e)
        try:
            if e.get("kind") in ("search", "api"):
                head, old_ref = e["kind"], e["kind"]
            else:
                if e["repo"] not in heads:
                    heads[e["repo"]] = gh(f"repos/{ORG}/{e['repo']}/commits/HEAD", jq=".sha").strip()
                head = heads[e["repo"]]
                old_ref = state.get(k, {}).get("ref") or e["since"]
            cur = snapshot(e, head)
            old = state.get(k) or (None if e.get("kind") in ("search", "api") else snapshot(e, old_ref))
            nxt[k] = {"ref": head, "sig": cur["sig"], **({"entries": cur["entries"]} if "entries" in cur else {}),
                      **({"text": cur["text"]} if "text" in cur else {}),
                      "seen": datetime.datetime.now().isoformat(timespec="minutes")}
            if old is None or old["sig"] == cur["sig"]:
                continue  # first sight of a search, or unchanged
            ch = {"key": k, "what": e["what"], "pages": e["pages"], "tier": e["tier"], "kind": e.get("kind", "file")}
            if e.get("kind") == "search":
                # code search is flaky (partial pages): confirm every candidate on the repo itself
                o, n = set(old.get("entries", [])), set(cur["entries"])
                cand_add, cand_rem = sorted(n - o), sorted(o - n)
                if len(cand_add) + len(cand_rem) > 40:
                    nxt[k] = {**old, "seen": nxt[k]["seen"], "note": "search looked partial; kept previous list"}
                    continue
                def has(repo):
                    try:
                        gh(f"repos/{ORG}/{repo}/contents/.iac/environments.yaml", jq=".name"); return True
                    except RuntimeError:
                        return False
                add = [r for r in cand_add if has(r)]
                rem = [r for r in cand_rem if not has(r)]
                ents = sorted((o | set(add)) - set(rem))
                nxt[k].update(entries=ents, sig="|".join(ents))
                if not (add or rem):
                    continue
                ch.update(added=add, removed=rem)
            elif e.get("kind") == "api":
                d = list(difflib.unified_diff(old.get("text", "").splitlines(), cur["text"].splitlines(), "old", "new", n=1, lineterm=""))
                ch.update(api=e["api"], diff=redact("\n".join(d[:120])))
            else:
                ch.update(repo=e["repo"], path=e["path"], old_ref=old_ref[:10], new_ref=head[:10], commits=why(e, old_ref, head))
                if e.get("kind") == "dir":
                    on = {x.split("@")[0]: x for x in old.get("entries", [])}
                    nn = {x.split("@")[0]: x for x in cur["entries"]}
                    ch.update(added=sorted(set(nn) - set(on)), removed=sorted(set(on) - set(nn)))
                    if not e.get("registry"):
                        ch["modified"] = sorted(n for n in set(on) & set(nn) if on[n] != nn[n])
                    if not (ch["added"] or ch["removed"] or (ch.get("modified") and ch["commits"])):
                        continue  # registry edits inside entries, or only bot commits
                else:
                    a = file_text(e["repo"], old["blob"]).splitlines()
                    b = file_text(e["repo"], cur["blob"]).splitlines()
                    d = list(difflib.unified_diff(a, b, "old", "new", n=2, lineterm=""))
                    real = [l for l in d if l[:1] in "+-" and not l.startswith(("+++", "---")) and not NOISE_LINE.search(l[1:])]
                    if not real:
                        continue  # only image tags moved
                    ch["diff"] = redact("\n".join(d[:200])) + ("\n… (diff cut at 200 lines)" if len(d) > 200 else "")
            changes.append(ch)
        except Exception as ex:  # one bad entry must not stop the rest
            errors.append(f"{k}: {ex}")
    os.makedirs(SD, exist_ok=True)
    if changes:
        json.dump({"generated": datetime.datetime.now().isoformat(timespec="minutes"), "tier": tier,
                   "changes": changes, "next_state": nxt, "errors": errors}, open(PENDING, "w"), indent=1)
    else:  # nothing to explain: accept the new refs straight away
        state.update(nxt)
        json.dump(state, open(STATE, "w"), indent=1)
    for er in errors:
        print("ERROR", er)
    print(f"CHECKED {len(nxt)} · CHANGES {len(changes)} · ERRORS {len(errors)}")
    for c in changes:
        print("  changed:", c["key"], "·", c["what"])


def ack():
    if not os.path.exists(PENDING):
        print("nothing pending"); return
    p = json.load(open(PENDING))
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    state.update(p["next_state"])
    json.dump(state, open(STATE, "w"), indent=1)
    os.replace(PENDING, os.path.join(SD, "last-applied.json"))
    print(f"accepted {len(p['next_state'])} entries")


def status():
    w = json.load(open(WATCH))
    state = json.load(open(STATE)) if os.path.exists(STATE) else {}
    for e in w["watch"]:
        s = state.get(key(e), {})
        print(f"{e['tier']:6} {s.get('seen', 'never'):16} {key(e)}")
    print("pending:", "yes" if os.path.exists(PENDING) else "no")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tier", choices=TIERS)
    ap.add_argument("--ack", action="store_true")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    ORG = json.load(open(WATCH))["org"]
    if a.ack:
        ack()
    elif a.status:
        status()
    elif a.tier:
        if os.path.exists(PENDING):
            print("PENDING: an earlier change is still waiting for the LLM step; not checking again"); sys.exit(0)
        run(a.tier)
    else:
        ap.print_help()
