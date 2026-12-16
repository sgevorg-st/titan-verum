#!/usr/bin/env python3
"""Personal settings: config/me.json (gitignored; copy of config/me.example.json, filled in by SETUP.md).
   python3 jobs/lib/me.py render <file>   → prints the file with {{KEY}} placeholders filled
   python3 jobs/lib/me.py get <key>       → prints one value"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def load():
    p = os.path.join(ROOT, "config", "me.json")
    if not os.path.exists(p):
        p = os.path.join(ROOT, "config", "me.example.json")
    me = json.load(open(p))
    me.setdefault("root", ROOT)
    return me

def render(text, me=None):
    me = me or load()
    for k, v in me.items():
        text = text.replace("{{" + k.upper() + "}}", str(v))
    return text

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "get"
    if cmd == "render":
        sys.stdout.write(render(open(sys.argv[2]).read()))
    elif cmd == "get":
        print(load().get(sys.argv[2], ""))
