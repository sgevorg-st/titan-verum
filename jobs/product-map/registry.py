# Summarise the Atlas assistants registry: one row per assistant.
# Usage: python3 registry.py <assistants-registry checkout> [--json]
# YAML is parsed with the system Ruby (no PyYAML on this machine).
import sys, os, json, re, subprocess
root = sys.argv[1]
src = json.loads(subprocess.check_output(["/usr/bin/ruby", "-ryaml", "-rjson", "-e",
    'h={}; Dir[ARGV[0]+"/assistants/*.yaml"].sort.each{|f| h[File.basename(f)]=YAML.load_file(f)}; puts JSON.generate(h)', root]))
rows = []
for f, d in sorted(src.items()):
    d = d or {}
    env = d.get("environments") or {}
    prod = env.get("prod") or {}
    url = prod.get("url", "") or ""
    host = re.sub(r"^https?://([^/]+).*", r"\1", url) if url else ""
    flags = []
    for kind in ("accessRules", "routingRules"):
        for r in d.get(kind) or []:
            fl = r.get("flag") if isinstance(r, dict) else None
            if fl: flags.append(f"{kind[0]}:{fl.get('flag')}={fl.get('enabled')}")
            elif isinstance(r, dict): flags.append(f"{kind[0]}:" + ",".join(r.keys()))
    rows.append(dict(
        file=f, id=d.get("id"),
        desc=" ".join((d.get("description") or "").split())[:160],
        prod=bool(prod.get("enabled")),
        host=host, comm=d.get("communicationStrategy"),
        roles=((d.get("requestProtocol") or {}).get("roles")),
        apps=d.get("supportedApplications"), pages=d.get("preferredPages"),
        flags=flags, sugg=(d.get("suggestions") or [])[:2]))
if "--json" in sys.argv: print(json.dumps(rows, indent=1))
else:
    for r in rows:
        print(f"{'PROD' if r['prod'] else '----'} {r['id']:<42} {r['comm'] or '':<5} {r['host'][:48]:<48} roles={r['roles']} apps={r['apps']} flags={r['flags']}")
        print(f"      {r['desc']}  | e.g. {r['sugg'][:1]}")
