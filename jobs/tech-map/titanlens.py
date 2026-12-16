# L3 · TitanLens overview: capability areas inside the titan-lens service and how they call each other.
# Areas group src/lib folders and packages; arrows come from the import graph (jobs/tech-map/tl_graph.py) plus HTTP calls.
T='titan-lens@3f06ab1'; o=[]
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,t,sub,cls,src,href=None,bold=True):
    cx=x+w/2; ty=y+h/2+(-3 if sub else 5); fw=' font-weight="600"' if bold else ''
    a=f'<a href="{href}">' if href else '<g>'
    s=f'{a}<title>{esc(src)}</title><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/><text class="t" x="{cx}" y="{ty}" text-anchor="middle"{fw}>{esc(t)}</text>'
    if sub: s+=f'<text class="s" x="{cx}" y="{ty+15}" text-anchor="middle">{esc(sub)}</text>'
    o.append(s+('</a>' if href else '</g>'))
def ln(d,src,cls='ln'): o.append(f'<path class="{cls}" d="{d}"><title>{esc(src)}</title></path>')
def lab(x,y,t,a='start',cls='lab'): o.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>')
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 640" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="artl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.plat{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.core{fill:#f3f3f3;stroke:#888}.edge{fill:#f7f3ea;stroke:#b9a27a;stroke-dasharray:6 4}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:13;fill:#222}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#artl)}.lnb{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#artl);stroke-dasharray:5 3}.lab{fill:#8a5a10;font-size:11}</style>')
L='titan-lens@3f06ab1 '
# callers
lab(20,14,'Callers','start','h')
box(20,22,200,40,'People in a browser','office staff · admins','user',L+'src/app/(app), src/app/(platform), src/app/(mobile)',bold=False)
box(250,22,200,40,'Host page','ST app · Aspire (embedded)','user',L+'packages/embed-sdk',bold=False)
box(790,22,140,40,'agentos agent','query_titanlens','user',L+'src/app/api/agent/answer',bold=False)
box(940,22,140,40,'MCP, API clients','tools · integrations','user',L+'src/app/api/mcp, src/app/api/v1',bold=False)
# surfaces
lab(20,88,'Surfaces','start','h')
box(20,96,430,50,'Web app UI','dashboards · explore · chat · admin · mobile · 920 files','box',L+'src/app/(app), (platform), (mobile); src/components')
box(470,96,200,50,'Embed SDK','runs in the host page · 231 files','box',L+'packages/embed-core, embed-react, embed-sdk; src/lib/embed')
ln('M120,62 V96',L+'src/app/(app)'); ln('M350,62 V80 H570 V96',L+'packages/embed-sdk')
# routes + headless
box(20,176,740,46,'HTTP routes  /api/*','78 route groups · 714 files · every UI and embed call lands here','box',L+'src/app/api/*; src/lib/api, src/lib/http')
box(790,176,290,46,'Headless: Answer API · MCP · v1','for agents and integrations · 71 files','ai',L+'src/app/api/agent, src/app/api/mcp, src/app/api/v1; src/lib/mcp, src/lib/mcp-server')
ln('M235,146 V176',L+'fetch("/api/…") from 286 UI files'); lab(241,166,'fetch /api')
ln('M570,146 V176',L+'packages/embed-core → /api/embed')
ln('M860,62 V176',L+'src/app/api/agent/answer'); ln('M1010,62 V176',L+'src/app/api/mcp; src/app/api/v1')
# domains
lab(20,252,'Domains','start','h')
box(20,262,300,56,'AI and agent','agent · NL→SQL · chat · insights · 757 files','ai',L+'src/lib/ai, chat, atlas, insights, companion, memory, goals; packages/agent-runtime, nl-query, intent-engine')
box(380,262,300,56,'BI content','dashboards · reports · notebooks · 334 files','box',L+'src/lib/dashboard(s), reports, report-books, notebooks, explore, viz, export, share')
box(740,262,340,56,'Delivery and alerts','subscriptions · schedules · email · monitors · 138 files','box',L+'src/lib/delivery, subscriptions, schedules, email, notifications, alerts, monitors',href='#/brain/st-tech/l3-titanlens-delivery')
for x,n,t in ((120,541,'AI'),(480,501,'BI'),(750,214,'Delivery')):
    ln(f'M{x},222 V262',f'{L}src/app/api/* → {t} area: {n} imports')
ln('M900,222 V246 H220 V262',L+'Headless → AI area: 174 imports (src/lib/mcp, src/app/api/agent → src/lib/ai, src/lib/chat)')
ln('M320,290 H380',L+'AI → BI: 135 imports (src/lib/ai → src/lib/dashboard, reports)')
ln('M740,290 H680',L+'Delivery → BI: 57 imports (src/lib/delivery → src/lib/reports, dashboards: renders the target)'); lab(684,284,'renders')
# semantic + query
box(20,360,500,56,'Semantic layer and governance','metrics · governance · modeling · parameters · 316 files','box',L+'src/lib/metrics, metrics-api, governance, modeling, semantic-import, entities, parameters')
box(580,360,500,56,'Query and data access','SQL · datasources · Snowflake · cache · 311 files','box',L+'src/lib/query, sql, datasources, snowflake, cache, tenantdata, saved-queries')
ln('M120,318 V360',L+'AI → Semantic: 252 imports')
ln('M260,318 V340 H760 V360',L+'AI → Query: 252 imports')
ln('M480,318 V360',L+'BI → Semantic: 165 imports'); ln('M620,318 V360',L+'BI → Query: 126 imports')
ln('M520,380 H580',L+'Semantic → Query: 136 imports'); ln('M580,396 H520',L+'Query → Semantic: 117 imports (a cycle)')
ln('M350,222 V360',L+'src/app/api/* → Semantic area: 568 imports')
ln('M710,222 V360',L+'src/app/api/* → Query area: 543 imports')
# core band
box(20,446,1020,52,'Platform core: used by every area','auth · tenants · db (Prisma) · cron and tick · audit · bus · config · logging · 454 files','core',L+'src/lib/auth, tenants, platform, db, audit, bus, config, logger, security, rate-limit, secrets')
# stores
lab(20,530,'Stores and providers (outside titan-lens)','start','h')
for x,t,s,src in ((20,'Postgres','per stamp · Prisma',L+'src/lib/db; prisma/schema.prisma'),(200,'Redis','cache · locks',L+'src/lib/redis.ts'),(380,'Service Bus','events',L+'src/lib/bus/service-bus.ts'),(560,'Snowflake','tenant data (L1)',L+'src/lib/snowflake/connection.ts'),(740,'Anthropic API','model calls',L+'src/lib/ai/claude.ts'),(920,'Email providers','Resend · SendGrid · Platform',L+'src/lib/email')):
    box(x,540,160,44,t,s,'plat',src)
ln('M100,498 V540',L+'src/lib/db'); ln('M280,498 V540',L+'src/lib/redis.ts'); ln('M460,498 V540',L+'src/lib/bus/service-bus.ts')
ln('M1060,416 V520 H640 V540',L+'src/lib/snowflake → Snowflake')
ln('M30,318 V330 H8 V600 H820 V584',L+'src/lib/ai/claude.ts → Anthropic API')
ln('M1075,318 V340 H1090 V610 H1000 V584',L+'src/lib/email → providers')
o.append('<text class="s" x="10" y="630">Boxes = grouped src/lib folders and packages · arrows = strongest imports or HTTP calls · core arrows left out · hover for counts</text>')
o.append('</svg></div>')
print(''.join(o))
