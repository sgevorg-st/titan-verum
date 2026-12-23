#!/usr/bin/env python3
"""Bring workstation changes into titan-verum, file by file, as a 3-way merge.

  python3 jobs/sync/from-workstation.py            # dry run: what would change
  python3 jobs/sync/from-workstation.py --apply    # write files (no commit)
  options: --ws <path> (default from map.json), --to <rev> (default HEAD), --base <sha> (default state.json)

For each file the workstation changed between base and to:
  skip    → listed in map.json "skip" (personal: desk, briefs, ai-mindshare, sources.json …)
  manual  → listed in map.json "manual": print the workstation diff; port by hand
  merge   → base = workstation@base, theirs = workstation@to, ours = titan-verum file,
            each with map.json renames/replacements applied, then `git merge-file`.
            titan-verum's own edits (templating) survive; clashes get conflict markers.
After --apply: fix conflicts, run the checks in jobs/sync/README.md, then set state.json to the new sha.
"""
import argparse, fnmatch, json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, "jobs", "sync")
MAP = json.load(open(os.path.join(HERE, "map.json")))
STATE_F = os.path.join(HERE, "state.json")


def git(ws, *a, ok_fail=False):
    r = subprocess.run(["git", "-C", ws, *a], capture_output=True, text=True)
    if r.returncode and not ok_fail:
        sys.exit(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r


def show(ws, rev, path):
    r = git(ws, "show", f"{rev}:{path}", ok_fail=True)
    return None if r.returncode else r.stdout


def mode(ws, rev, path):
    out = git(ws, "ls-tree", rev, "--", path, ok_fail=True).stdout.split()
    return out[0] if out else None


def match(path, globs):
    return any(fnmatch.fnmatch(path, g) for g in globs)


def tv_path(path):
    for a, b in MAP["rename_paths"]:
        if path.startswith(a):
            return b + path[len(a):]
    return path


def transform(path, text):
    if text is None:
        return None
    flt = MAP.get("json_filters", {}).get(path)
    if flt:
        text = json_filter(text, flt)
    for a, b in MAP["replace_text"]:
        text = text.replace(a, b)
    for a, b in MAP.get("replace_regex", []):
        text = re.sub(a, b, text, flags=re.M)
    return text


def json_filter(text, flt):
    """Drop watch entries that only serve personal pages; strip those pages elsewhere. Normalises formatting."""
    d = json.loads(text)
    pre = flt.get("drop_pages_prefix")
    if isinstance(pre, list):
        pre = tuple(pre)  # str.startswith takes a tuple: any of these prefixes
    if pre and isinstance(d.get("watch"), list):
        keep = []
        for w in d["watch"]:
            pages = [p for p in w.get("pages", []) if not p.startswith(pre)]
            if w.get("pages") and not pages:
                continue
            if "pages" in w:
                w["pages"] = pages
            keep.append(w)
        d["watch"] = keep
    return json.dumps(d, indent=1, ensure_ascii=False) + "\n"


def norm_ours(path, text):
    """Bring titan-verum's JSON to the same formatting as transformed workstation JSON, so the merge sees content only."""
    if text is not None and path in MAP.get("json_filters", {}):
        return json.dumps(json.loads(text), indent=1, ensure_ascii=False) + "\n"
    return text


def merge(ours, base, theirs):
    with tempfile.TemporaryDirectory() as td:
        fs = []
        for n, t in (("ours", ours), ("base", base), ("theirs", theirs)):
            p = os.path.join(td, n)
            open(p, "w").write(t)
            fs.append(p)
        r = subprocess.run(["git", "merge-file", "-p", "-L", "titan-verum", "-L", "base", "-L", "workstation", *fs],
                           capture_output=True, text=True)
        return r.stdout, r.returncode  # returncode = number of conflicts (<0 on error)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=os.path.normpath(os.path.join(ROOT, MAP["workstation"])))
    ap.add_argument("--base", default=json.load(open(STATE_F))["workstation"])
    ap.add_argument("--to", default="HEAD")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    to = git(a.ws, "rev-parse", "--short", a.to).stdout.strip()
    print(f"workstation {a.base}..{to}  ({a.ws})\n")

    rows = git(a.ws, "diff", "--name-status", "--no-renames", a.base, to).stdout.splitlines()
    out = {k: [] for k in ("skip", "manual", "same", "write", "delete", "conflict", "missing")}
    for row in rows:
        st, path = row.split("\t", 1)
        if path in MAP["manual"]:
            out["manual"].append(path); continue
        if match(path, MAP["skip"]):
            out["skip"].append(path); continue
        tp = tv_path(path)
        dst = os.path.join(ROOT, tp)
        base = transform(path, show(a.ws, a.base, path))
        theirs = transform(path, show(a.ws, to, path))
        ours = norm_ours(path, open(dst).read() if os.path.exists(dst) else None)

        if theirs is None:  # deleted in workstation
            if ours is None:
                out["same"].append(tp)
            elif ours == base:
                out["delete"].append(tp)
                if a.apply: os.remove(dst)
            else:
                out["conflict"].append(f"{tp}  (deleted in workstation, changed here: decide by hand)")
            continue
        if ours is None and base is not None:  # titan-verum dropped it on purpose
            out["missing"].append(tp); continue
        if ours == theirs:
            out["same"].append(tp); continue
        text, n = merge(ours or "", base or "", theirs)
        (out["conflict"] if n else out["write"]).append(tp + (f"  ({n} conflict{'s' * (n > 1)})" if n else ""))
        if a.apply:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w").write(text)
            if mode(a.ws, to, path) == "100755":
                os.chmod(dst, 0o755)

    labels = {"write": "merged clean", "conflict": "CONFLICTS (fix the markers)", "delete": "deleted",
              "manual": "manual (port by hand; see map.json for why)", "missing": "dropped in titan-verum (not touched)",
              "same": "already here", "skip": "skipped (personal)"}
    for k in ("write", "conflict", "delete", "manual", "missing", "same", "skip"):
        if out[k]:
            print(f"{labels[k]}: {len(out[k])}")
            for p in out[k]:
                print(f"  {p}")
    if out["manual"]:
        print(f"\nmanual diffs: git -C {a.ws} diff {a.base} {to} -- {' '.join(out['manual'])}")

    touched = [p.split("  ")[0] for p in out["write"] + out["conflict"]]
    hits = []
    for p in touched:
        f = os.path.join(ROOT, p)
        if a.apply and os.path.exists(f):
            for i, line in enumerate(open(f, errors="replace"), 1):
                if re.search(MAP["scrub"], line):
                    hits.append(f"  {p}:{i}: {line.strip()[:140]}")
    if hits:
        print("\nscrub hits (personal words left; rewrite or confirm):")
        print("\n".join(hits))
    if a.apply:
        print(f"\nWhen everything is fixed and checked: set jobs/sync/state.json to {{\"workstation\": \"{to}\"}}")
    else:
        print("\nDry run. Add --apply to write.")


if __name__ == "__main__":
    main()
