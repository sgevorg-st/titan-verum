#!/usr/bin/env python3
"""Builds the zoom map: one graph of everything the AI products do, from product down to tool, linked to tech.
Reads local clones (fresh pulls) and writes brain/st-product/graph.json. Same input, same output.
  python3 jobs/product-map/graph.py            write
  python3 jobs/product-map/graph.py --check    exit 1 if the file would change
Node: id, name, kind, status, what, example, who[], tech[{label,href}], src[{label,url}], children[], note
"""
import ast, glob, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
ST = os.path.expanduser('~/work/st'); OUT = os.path.join(ROOT, 'brain/st-product/graph.json')
T = '#/brain/st-tech/'; G = T + 'glossary#'; P = '#/brain/st-product/'

def sh(repo, *a): return subprocess.run(['git', '-C', os.path.join(ST, repo), *a], capture_output=True, text=True).stdout
def head(repo, ref='HEAD'): return sh(repo, 'rev-parse', '--short=7', ref).strip()
def gh(repo, sha, path, label=None): return {'label': label or f'{repo}@{sha} {path}', 'url': f'https://github.com/servicetitan/{repo}/blob/{sha}/{path}'}
def first_sentence(s, n=220):
    s = re.sub(r'\s+', ' ', (s or '')).strip()
    m = re.search(r'^(.{20,}?[.!?])(\s|$)', s)
    s = m.group(1) if m else s
    return s if len(s) <= n else s[:n - 1].rstrip() + '…'
def slug(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')

N = {}
def node(id, name, kind, status='', what='', example='', who=None, tech=None, src=None, note='', children=None):
    n = N.setdefault(id, {'id': id, 'children': []})
    n.update({k: v for k, v in dict(name=name, kind=kind, status=status, what=what, example=example, who=who or [],
                                     tech=tech or [], src=src or [], note=note).items() if v or k not in n})
    for c in children or []:
        if c not in n['children']: n['children'].append(c)
    return id
def link(parent, child):
    if child not in N[parent]['children']: N[parent]['children'].append(child)

def src_from_text(text):
    """'repo@sha path; path2' strings from the page generators → GitHub links (first repo@sha wins for later bare paths)."""
    out = []; repo = sha = None
    for part in re.split(r';\s*', text or ''):
        m = re.match(r'\s*([\w.-]+)@([0-9a-f]{7,})\s+(.*)', part)
        if m: repo, sha, rest = m.group(1), m.group(2), m.group(3)
        else: rest = part
        p = re.match(r'\s*([\w./()\[\]*<>-]+/[\w./()\[\]*<>-]*|[\w.-]+\.(?:ts|tsx|py|cs|yaml|json|tf|md))', rest or '')
        if repo and p and '*' not in p.group(1) and '<' not in p.group(1):
            out.append(gh(repo, sha, p.group(1).rstrip('/'), f'{repo}@{sha} {rest.strip()}'))
        elif rest.strip():
            out.append({'label': (f'{repo}@{sha} ' if repo else '') + rest.strip(), 'url': ''})
    return out

def tech_from_href(href):
    if not href: return []
    name = href.split('/')[-1].replace('glossary#', '').replace('-', ' ')
    return [{'label': name, 'href': href}]

# ---------------- agentos: tools, plugins, skills ----------------
AOS = head('agentos'); PLS = head('agentos-plugins')
man_src = open(os.path.join(ST, 'agentos/agent-runtime/src/tools/default_manifest.py')).read()
tree = ast.parse(man_src); MAN = {}; DEMO = set()
for n in tree.body:
    tg = getattr(n, 'target', None) or (n.targets[0] if isinstance(n, ast.Assign) else None)
    if getattr(tg, 'id', '') == 'DEFAULT_TOOL_MANIFEST': MAN = ast.literal_eval(n.value)
    if getattr(tg, 'id', '') == 'DEMO_ONLY_AR_TOOLS':
        DEMO = {e.value for e in ast.walk(n.value) if isinstance(e, ast.Constant) and isinstance(e.value, str)}
TOOL_TECH = {'query_titanlens': [{'label': 'TitanLens Answer API', 'href': P + 'f1-titanlens'}],
             'read_context': [{'label': 'TitanLens context', 'href': T + 'l3-titanlens'}],
             'query_snowflake': [{'label': 'Snowflake', 'href': G + 'snowflake'}]}
def tool_node(name):
    """agentos tool, Tool Hub action, or local workbench MCP name → one node id."""
    raw = name
    if name.startswith('toolhub:ref:'):
        ref = name[len('toolhub:ref:'):]; short = re.sub(r'^[\w-]+://', '', ref)
        return node('tool:' + ref, short.split('@')[0], 'Tool Hub action', 'live',
                    'An action published in Tool Hub, called over MCP with the user’s token.', '', [],
                    [{'label': 'Tool Hub', 'href': G + 'tool-hub'}, {'label': 'agent-runtime', 'href': G + 'agent-runtime'}],
                    [gh('agentos', AOS, 'agent-runtime/src/cell_runtime/harness/toolhub_tools.py')], 'Catalogue lives in Tool Hub, outside these repos.')
    m = re.match(r'mcp__[\w-]+__(\w+)$', name)
    if m: name = m.group(1)
    if name in MAN:
        e = MAN[name]; mod = e['module'].split(':')[0].replace('src.', 'agent-runtime/src/').replace('.', '/') + '.py'
        return node('tool:' + name, e.get('display_name') or name, 'agentos tool · ' + e.get('category', ''),
                    'demo' if name in DEMO else 'live', first_sentence(re.sub(r'^USE WHEN\s*', 'Use when ', e['description'])), '', [],
                    TOOL_TECH.get(name, []) + [{'label': 'agent-runtime', 'href': G + 'agent-runtime'}],
                    [gh('agentos', AOS, mod, f'agentos@{AOS} {mod} · {name}')], f'Tool name: {name}')
    if m:
        server = raw.split('__')[1]
        return node('tool:' + name, name.replace('_', ' '), 'workbench tool (local MCP server)', 'off',
                    f'A tool from the local workbench MCP server “{server}”, used while building and testing the skill. Not in the agentos runtime manifest.',
                    '', [], [{'label': 'agent-runtime', 'href': G + 'agent-runtime'}], [], f'Declared as “{raw}”.')
    return node('tool:' + name, name, 'tool (not in agentos manifest)', 'unknown', '', '', [], [], [],
                f'Declared as “{raw}” in a skill but not in agentos default_manifest.py.')

# skill frontmatter via system Ruby (no PyYAML here)
skill_dirs = sorted(glob.glob(os.path.join(ST, 'agentos-plugins/plugins/*/.claude/skills/*/SKILL.md')))
fms = []
for f in skill_dirs:
    t = open(f).read(); m = re.match(r'---\n(.*?)\n---', t, re.S); fms.append(m.group(1) if m else '')
bad = []
rb = subprocess.run(['/usr/bin/ruby', '-rdate', '-ryaml', '-rjson', '-e',
                     'puts JSON.generate(JSON.parse(STDIN.read).map{|s| (YAML.safe_load(s, permitted_classes: [Date]) rescue {}) || {}})'],
                    input=json.dumps(fms), capture_output=True, text=True, check=True)
FM = json.loads(rb.stdout)

ROWS = json.loads(subprocess.run([sys.executable, os.path.join(HERE, 'registry.py'), os.path.join(ST, 'assistants-registry'), '--json'], capture_output=True, text=True, check=True).stdout)
RGS = head('assistants-registry')
ROLE_ASSIST = {}  # role -> registry row
for r in ROWS:
    for role in (r.get('roles') or []):
        if r['id'].startswith('agentos_'): ROLE_ASSIST[role] = r

PLUG = {}
for f, fm in zip(skill_dirs, FM):
    d = os.path.dirname(f); plugin = d.split('/plugins/')[1].split('/')[0]; sk = os.path.basename(d)
    mf = os.path.join(d, 'skill-manifest.json'); man = json.load(open(mf)) if os.path.exists(mf) else {}
    rel = os.path.relpath(f, os.path.join(ST, 'agentos-plugins'))
    ex = ''
    for ec in sorted(glob.glob(os.path.join(ST, f'agentos-plugins/plugins/{plugin}/eval-cases/*.json'))):
        try:
            e = json.load(open(ec))
            if e.get('skill') == sk and (e.get('trigger') or {}).get('prompt'): ex = '“' + e['trigger']['prompt'].strip() + '”'; break
        except Exception: pass
    roles = man.get('persona_refs') or []
    sent = [r for r in roles if r in ROLE_ASSIST]
    cls = man.get('production_classification', '')
    status = 'test' if cls == 'test-enablement' else ('cohort' if sent or man.get('access') == 'system' else 'unreached')
    at = fm.get('allowed-tools') or []
    if isinstance(at, str): at = re.split(r'[\s,]+', at)
    tools = [t for t in at if isinstance(t, str) and t]
    note = []
    if man.get('access') == 'system': note.append('System skill: loaded for every role.')
    if roles and not sent: note.append('No Atlas assistant sends these roles; only the role-less agentos_connection could reach it.')
    when = fm.get('when_to_use') or ''
    sid = node(f'skill:{plugin}/{sk}', sk.replace('-', ' '), 'agentos skill', status,
               first_sentence(fm.get('description') or ''), ex or ('When: ' + first_sentence(when, 160) if when else ''), roles,
               [{'label': 'context-engine (skills)', 'href': G + 'context-engine'}, {'label': 'agent cell', 'href': G + 'agent-cells'}, {'label': 'L3 agentos', 'href': T + 'l3-agentos'}],
               [gh('agentos-plugins', PLS, rel)], ' '.join(note))
    for t in tools: link(sid, tool_node(t))
    for dep in man.get('skill_dependencies') or []:
        PLUG.setdefault('_deps', []).append((sid, dep))
    PLUG.setdefault(plugin, []).append((sid, roles))
deps = PLUG.pop('_deps', [])
by_name = {i.split('/')[-1]: i for i in N if i.startswith('skill:')}
for sid, dep in deps:
    if dep in by_name: link(sid, by_name[dep])

plugin_ids = []
for plugin in sorted(PLUG):
    pj = os.path.join(ST, f'agentos-plugins/plugins/{plugin}/.claude-plugin/plugin.json')
    desc = json.load(open(pj)).get('description', '') if os.path.exists(pj) else ''
    roles = sorted({r for _, rs in PLUG[plugin] for r in rs})
    sts = {N[s]['status'] for s, _ in PLUG[plugin]}
    st = 'cohort' if 'cohort' in sts else ('unreached' if 'unreached' in sts else 'test')
    pid = node('plugin:' + plugin, plugin.replace('-', ' '), 'agentos plugin', st, first_sentence(desc), '', roles,
               [{'label': 'context-engine (skills)', 'href': G + 'context-engine'}],
               [gh('agentos-plugins', PLS, f'plugins/{plugin}')], f'{len(PLUG[plugin])} skills', [s for s, _ in PLUG[plugin]])
    plugin_ids.append(pid)

all_roles = sorted({r for p in PLUG.values() for _, rs in p for r in rs} | set(ROLE_ASSIST))
role_ids = []; unreached_ids = []
for role in all_roles:
    r = ROLE_ASSIST.get(role)
    kids = [f'plugin:{p}' for p in sorted(PLUG) if any(role in rs for _, rs in PLUG[p])]
    if r:
        flags = [f.split('=')[0][2:] for f in r.get('flags', []) if f.startswith('a:agent-os-demo')]
        rid = node('role:' + role, role.replace('_', ' '), 'agentos role assistant', 'cohort', first_sentence(r.get('desc', '')),
                   ('“' + r['sugg'][0] + '”') if r.get('sugg') else '', [role],
                   [{'label': 'AIS routing', 'href': P + 'f2-atlas-ask'}, {'label': 'agent-runtime', 'href': G + 'agent-runtime'}],
                   [gh('assistants-registry', RGS, f'assistants/{r["id"]}.yaml')],
                   (f'Flag {flags[0]}. ' if flags else '') + f'{len(kids)} plugins have skills for this role.' + ('' if kids else ' No skills target this role.'), kids)
        role_ids.append(rid)
    else:
        rid = node('role:' + role, role.replace('_', ' '), 'role in skills only', 'unreached', 'Skills target this role, but no Atlas assistant sends it.',
                   '', [role], [{'label': 'agent-runtime', 'href': G + 'agent-runtime'}], [], f'{len(kids)} plugins have skills for it.', kids)
        unreached_ids.append(rid)

tool_ids = sorted({c for p in plugin_ids for s in N[p]['children'] for c in N[s]['children'] if c.startswith('tool:')} |
                  {'tool:' + t for t in MAN}, key=lambda i: ((N[i]['name'].lower() if i in N else i), i))   # id breaks name ties, so runs match
for t in MAN: tool_node(t)
node('agentos:roles', 'By role', 'group', 'cohort', 'The 16 roles Atlas sends to agentos, each behind its own demo flag. A role sees the skills tagged for it.',
     '', [], [], [], '', role_ids)
node('agentos:unreached', 'Roles nobody sends', 'group', 'unreached', 'Roles that skills are written for, which no Atlas assistant sends.', '', [], [], [], '', unreached_ids)
node('agentos:plugins', 'By plugin', 'group', 'cohort', f'All {len(plugin_ids)} plugins in agentos-plugins, each a package of skills for one job.', '', [], [], [], '', plugin_ids)
node('agentos:tools', 'All tools', 'group', 'live', f'Every tool an agentos agent can call: the {len(MAN)} in the runtime manifest plus Tool Hub actions skills name.', '', [],
     [{'label': 'agent-runtime', 'href': G + 'agent-runtime'}], [gh('agentos', AOS, 'agent-runtime/src/tools/default_manifest.py')], '', tool_ids)
node('agentos', 'agentos catalogue', 'catalogue', 'cohort',
     f'Everything an agentos agent can do: {len(role_ids)} roles, {len(plugin_ids)} plugins, {sum(1 for i in N if i.startswith("skill:"))} skills, {len(tool_ids)} tools.',
     '', [], [{'label': 'L3 agentos', 'href': T + 'l3-agentos'}, {'label': 'ask Atlas journey', 'href': P + 'f2-atlas-ask'}], [], '',
     ['agentos:roles', 'agentos:plugins', 'agentos:tools', 'agentos:unreached'])

# ---------------- Atlas: F1 boxes ----------------
from f1_atlas import ATLAS
from f1_atlas_v2 import ATLAS_V2
def cap(prefix, box, extra_children=()):
    st, name, eg, how, href, src = box
    return node(f'{prefix}:{slug(name)}', name, 'capability', st, how, eg, [], tech_from_href(href), src_from_text(src), '', list(extra_children))
SPECIAL = {'16 role assistants': role_ids, 'agentos for everything': plugin_ids}
atlas_cols = []
for title, boxes in ATLAS:
    kids = [cap('atlas', b, SPECIAL.get(b[1], ())) for b in boxes]
    atlas_cols.append(node('atlas:col:' + slug(title), title, 'group', '', '', '', [], [], [], '', kids))
ASKS = head('ti-assist-fe'); AIS = head('assist-interaction-service')
node('atlas', 'Atlas', 'product', 'live', 'The AI panel in the ST web app: one chat panel, one router (AIS), many assistants behind it.',
     '“How to book a new job?” → the support bot answers', [], [{'label': 'L2 AI area', 'href': T + 'l2-ai'}, {'label': 'Atlas by part', 'href': P + 'f1-atlas'}, {'label': 'Atlas by persona', 'href': P + 'f1-atlas-by-persona'}],
     [gh('ti-assist-fe', ASKS, 'packages/ti-assist'), gh('assist-interaction-service', AIS, 'src'), gh('assistants-registry', RGS, 'assistants')], '', atlas_cols)

# by persona (same boxes, reused ids where the box already exists)
persona_cols = []
V2_NAMES = {}
role_groups = {'agentos owner': ['role:owner'],
               '9 agentos office roles': [f'role:{r}' for r in ['office_manager', 'customer_service_rep', 'dispatcher', 'ar_clerk', 'marketing', 'sales', 'agreement_coordinator', 'commercial_sales_ae', 'field_manager']],
               '4 agentos technician roles': [f'role:{r}' for r in ['field_technician', 'maintenance', 'pest_lawn_technician', 'pool_spa_maintenance_technician']],
               'agentos foreman · PM': ['role:foreman', 'role:project_manager']}
for title, boxes in ATLAS_V2:
    kids = []
    for b in boxes:
        bid = f'atlas:{slug(b[1])}'
        kids.append(bid if bid in N else cap('atlas', b, [r for r in role_groups.get(b[1], []) if r in N]))
    persona_cols.append(node('persona:' + slug(title), V2_NAMES.get(title, title), 'persona', '', '', '', [], [], [], '', kids))

# ---------------- TitanLens: F1 features, agent tools, code areas ----------------
TLS = head('titan-lens', 'origin/master')
def tl_show(path): return subprocess.run(['git', '-C', os.path.join(ST, 'titan-lens'), 'show', f'origin/master:{path}'], capture_output=True, text=True).stdout
def tl_ls(path): return subprocess.run(['git', '-C', os.path.join(ST, 'titan-lens'), 'ls-tree', '--name-only', 'origin/master', path], capture_output=True, text=True).stdout.split()
tl_tools = []
for f in tl_ls('src/lib/ai/agent/tools/'):
    if not f.endswith('.ts') or '.test.' in f: continue
    s = tl_show(f)
    for m in re.finditer(r'\n\s+name:\s*"([a-z][a-z0-9_]+)",', s):
        rest = s[m.end():m.end() + 3000]
        d = re.search(r'\bdescription:\s*((?:(?:"(?:[^"\\]|\\.)*"|`[^`]*`|\'(?:[^\'\\]|\\.)*\')\s*\+?\s*)+)', rest)
        desc = ' '.join(re.findall(r'"((?:[^"\\]|\\.)*)"|`([^`]*)`|\'((?:[^\'\\]|\\.)*)\'', d.group(1)) and
                        [''.join(x) for x in re.findall(r'"((?:[^"\\]|\\.)*)"|`([^`]*)`|\'((?:[^\'\\]|\\.)*)\'', d.group(1))]) if d else ''
        tid = node('tltool:' + m.group(1), m.group(1).replace('_', ' '), 'TitanLens agent tool', 'live', first_sentence(desc.replace('\\n', ' ')), '', [],
                   [{'label': 'L3 TitanLens · AI and agent', 'href': T + 'l3-titanlens'}], [gh('titan-lens', TLS, f, f'titan-lens@{TLS} {f} · {m.group(1)}')])
        if tid not in tl_tools: tl_tools.append(tid)
tl_tools.sort(key=lambda i: N[i]['name'])

areas_src = open(os.path.join(ROOT, 'jobs/tech-map/tl_areas.py')).read()
AREAS = ast.literal_eval(re.search(r'\nA=(\{.*?\n\})', areas_src, re.S).group(1))
AREA_NAME = {'web': 'Web app UI', 'admin': 'Platform admin', 'mobile': 'Mobile', 'embed': 'Embed SDK', 'api': 'HTTP routes', 'headless': 'Headless (Answer API, MCP, v1)',
             'ai': 'AI and agent', 'bi': 'BI content', 'semantic': 'Semantic and governance', 'query': 'Query and data access', 'delivery': 'Delivery and alerts', 'core': 'Platform core'}
def folder_blurb(folder):
    files = [f for f in tl_ls(folder + '/') if re.search(r'\.(ts|tsx)$', f) and '.test.' not in f]
    pick = next((f for f in files if f.endswith('/index.ts')), files[0] if files else None)
    if not pick: return '', 0
    s = tl_show(pick)
    m = re.search(r'/\*\*?(.*?)\*/', s, re.S) or re.search(r'((?:\n?//[^\n]*)+)', s)
    txt = re.sub(r'^\s*(\*|//)\s?', '', m.group(1), flags=re.M) if m else ''
    txt = re.sub(r'^(Blueprint:[^\n]*|-{3,}|eslint[^\n]*)\n?', '', txt.strip(), flags=re.M)
    return first_sentence(txt, 180), len(files)
area_ids = []
for key, units in AREAS.items():
    kids = []
    for u in units:
        kind, name = u.split(':', 1)
        path = {'lib': 'src/lib/', 'pkg': 'packages/', 'api': 'src/app/api/', 'app': 'src/app/', 'src': 'src/'}[kind] + name
        if kind == 'app' and not tl_ls(path + '/'): continue
        blurb, nfiles = folder_blurb(path)
        if kind == 'pkg':
            try: blurb = first_sentence(json.loads(tl_show(path + '/package.json')).get('description', '')) or blurb
            except Exception: pass
        if not nfiles: continue
        kids.append(node(f'tlmod:{path}', path.split('/')[-1], 'TitanLens module', 'live', blurb, '', [],
                         [{'label': 'L3 TitanLens', 'href': T + 'l3-titanlens'}], [gh('titan-lens', TLS, path)], f'{nfiles} source files (top level)'))
    area_ids.append(node('tlarea:' + key, AREA_NAME.get(key, key), 'TitanLens code area', 'live', '', '', [],
                         [{'label': 'L3 TitanLens', 'href': T + 'l3-titanlens'}], [], f'{len(kids)} modules', kids))
from f1 import TITANLENS
tl_cols = []
for title, boxes in TITANLENS:
    kids = []
    for b in boxes:
        st, name, eg, how, href, src = b
        extra = tl_tools if name == 'Chat agent' else []
        kids.append(node(f'tl:{slug(name)}', name, 'capability', st, how, eg, [], tech_from_href(href), src_from_text(src), '', extra))
    tl_cols.append(node('tl:col:' + slug(title), title, 'group', '', '', '', [], [], [], '', kids))
node('tl:areas', 'Code areas', 'group', 'live', 'The same app seen as code: the 12 areas on L3 TitanLens and their modules.', '', [],
     [{'label': 'L3 TitanLens', 'href': T + 'l3-titanlens'}], [], '', area_ids)
node('titanlens', 'TitanLens', 'product', 'live', 'BI app with its own agent: dashboards, chat, insights, scheduled delivery, and APIs other systems call.',
     '“Top technicians by revenue last month?” → SQL → chart', [], [{'label': 'L3 TitanLens', 'href': T + 'l3-titanlens'}, {'label': 'features page', 'href': P + 'f1-titanlens'}],
     [gh('titan-lens', TLS, 'src')], 'Prod access is granted per tenant by an admin.', tl_cols + ['tl:areas'])

node('bypersona', 'By persona', 'view', '', 'Atlas grouped by who each assistant serves, in F0’s row order.', '', [], [{'label': 'F0 experiences', 'href': P + 'f0-experiences'}], [], '', persona_cols)
node('root', 'ST AI products', 'root', '', 'Everything Atlas and TitanLens do, from product down to the tool an agent calls. Click a box to zoom in.', '', [],
     [{'label': 'tech map', 'href': T + 'index'}, {'label': 'product pages', 'href': P + 'index'}], [], '', ['atlas', 'titanlens', 'agentos', 'bypersona'])

# parents (for "also under" and breadcrumbs)
for n in N.values(): n['parents'] = []
for n in list(N.values()):
    for c in n['children']:
        if c in N and n['id'] not in N[c]['parents']: N[c]['parents'].append(n['id'])
missing = sorted({c for n in N.values() for c in n['children'] if c not in N})
out = {'built_from': {'agentos': AOS, 'agentos-plugins': PLS, 'assistants-registry': RGS, 'titan-lens': TLS, 'ti-assist-fe': ASKS, 'assist-interaction-service': AIS},
       'counts': {k: sum(1 for i in N if i.startswith(k + ':')) for k in ['role', 'plugin', 'skill', 'tool', 'tltool', 'tlmod']},
       'nodes': dict(sorted(N.items()))}
txt = json.dumps(out, ensure_ascii=False, indent=0, sort_keys=True)
if missing: print('MISSING children:', missing[:10], file=sys.stderr)
if '--check' in sys.argv:
    same = os.path.exists(OUT) and open(OUT).read() == txt
    print('same' if same else 'DIFFERS'); sys.exit(0 if same else 1)
open(OUT, 'w').write(txt); print('wrote', OUT, out['counts'], 'nodes', len(N))
