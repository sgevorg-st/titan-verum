#!/usr/bin/env python3
"""Static export: writes site/data.js so index.html also works from file:// (no live updates).
For the live version run: python3 site/server.py
"""
import json, sys
import scan


def main():
    data = scan.scan()
    (scan.SITE / "data.js").write_text("window.SITE_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n")
    print(f"built {len(data['docs'])} docs, {len(data['repos'])} repos -> site/data.js")


if __name__ == "__main__":
    sys.exit(main())
