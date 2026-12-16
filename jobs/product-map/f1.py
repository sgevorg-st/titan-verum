# F1 · Capabilities (Now): one product's features as columns of boxes, coloured by prod status.
# Each box: name, a concrete example, how it works, click → tech page, hover → repo@commit source.
#   python3 jobs/product-map/f1.py titanlens|atlas
import sys
T='#/brain/st-tech/'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')

TL='titan-lens@87ee57e '
FF=TL+'src/lib/config/feature-flags.ts '
TLP=T+'l3-titanlens'; TLD=T+'l3-titanlens-delivery'
# column: (title, [ (status, name, line2, href, source) ])
TITANLENS=[
 ('Analyze',[
  ('live','Dashboards','Ops manager loops revenue tiles on the office TV','widgets · filters · TV playlists',TLP,TL+'src/app/(app)/dashboard, tv; src/lib/dashboard'),
  ('live','Explore','Pick a metric, slice it by business unit, or write SQL','semantic · SQL · builder',TLP,TL+'src/app/(app)/explore/page.tsx; src/lib/explore'),
  ('live','Notebooks','An analyst mixes queries and notes into one write-up','cells of queries and notes',TLP,TL+'src/app/(app)/notebooks; src/lib/notebooks'),
  ('live','Scenarios · what-if','Move a lever (credit memos −10%), see the projected metric','flag, default on',TLP,FF+'whatIfSimulation; src/app/(app)/scenarios'),
 ]),
 ('Ask and explain',[
  ('live','Chat agent','“Top technicians by revenue last month?” → SQL → chart','≤12 tool steps · question → SQL',TLP,TL+'src/app/api/chat/route.ts; packages/agent-runtime, nl-query'),
  ('live','Explain the change','“Why did revenue drop?” → which mix moved, by dimension','flag, default on',TLP,FF+'rootCauseDecomposition'),
  ('off','Warm facts · snapshots','Answer from a dashboard’s own numbers, with an as-of time','cached answers, default off',TLP,FF+'warmFacts, scenarioSnapshots, prewarmAutoWarm'),
  ('off','AgentOS context docs','TitanLens answers read agentos context documents','flag, default off',T+'l2-ai',FF+'contextService'),
 ]),
 ('Monitor and act',[
  ('live','Insights','Daily “what changed and why” across the top metrics','autonomous analyst, default on',TLP,FF+'autonomousAnalyst; src/app/(app)/insights; src/lib/analyst'),
  ('live','Atlas companion page','See what Atlas learned about you; approve its proposals','TitanLens’s own Atlas',TLP,TL+'src/app/(app)/atlas/page.tsx; src/lib/companion; src/app/api/atlas/companion'),
  ('live','Monitors · alerts','Get told when a watched metric crosses its threshold','metric watchers · notifications',TLP,TL+'src/app/(app)/monitors, alerts; src/lib/monitors'),
  ('live','Goals · actions','Set a revenue target; an insight becomes an owned action','flag actionAutomation, on',TLP,TL+'src/app/(app)/goals, actions; '+FF+'actionAutomation'),
 ]),
 ('Share and deliver',[
  ('live','Reports · books · stories','Bundle reports into a monthly book or a narrated story','built and shared artifacts',TLP,TL+'src/app/(app)/reports, report-books, stories; src/lib/reports'),
  ('live','Scheduled subscriptions','Each Monday, managers get the revenue book by email','email · Teams · push · opt-out',TLD,TL+'src/app/api/cron/subscription-delivery/route.ts; src/lib/delivery'),
  ('setting','Two-way Atlas email · Slack','Reply to the email with a question; Atlas answers in thread','webhook → agent turn',TLD,TL+'src/app/api/email/inbound/route.ts; src/app/api/cron/email-inbound, slack-inbound; provider-config.ts inboundDomain (per org)'),
  ('off','Phone · streaming voice','Call in and ask; Atlas speaks the answer','relay off in every env',TLP,TL+'.iac/tf/modules/stamp/helm-release/main.tf voice_relay_environments = []; src/lib/companion/voice-relay.ts'),
 ]),
 ('Data and meaning',[
  ('live','Metrics library','One certified definition of Revenue that everyone uses','certified metrics · definitions',TLP,TL+'src/app/(app)/metric-library; src/lib/metrics'),
  ('live','Semantic models','Import ThoughtSpot or dbt models; AI drafts the rest','auto-modeling · imports',TLP,FF+'semanticAutoModeling, dbtSync; src/app/(app)/semantic-models'),
  ('live','Data sources','Snowflake tables; each tenant sees only its own rows','Snowflake · tenant-scoped',TLP,TL+'src/app/(app)/data-sources; src/lib/snowflake, datasources'),
  ('live','Benchmarks','How do my close rates compare to top-decile peers?','peer deciles per metric',TLP,TL+'src/app/(app)/benchmarks'),
 ]),
 ('For other systems',[
  ('live','Answer API','agentos asks “revenue by BU last month”, gets one answer','one question in, one answer out',T+'l2-ai',TL+'src/app/api/agent/answer/route.ts; caller agentos query_titanlens in prod: agentos@996d227 .iac/tf/modules/stamp/helm-release.tf line 391'),
  ('live','MCP server','An agent lists dashboards and runs metrics as tools','agentos uses it in QA only',TLP,TL+'src/app/api/mcp; src/lib/mcp-server; agentos@996d227 .iac/tf/modules/stamp/helm-release.tf line 422 (qa only)'),
  ('live','Public API /api/v1','Another app reads a report’s data','read artifacts and data',TLP,TL+'src/app/api/v1'),
  ('live','Embed SDK','A TitanLens chart inside another product’s page','widgets inside host pages',TLP,TL+'packages/embed-core, embed-react, embed-sdk'),
 ]),
]

def wrap(t,n):
    w=t.split(); lines=['']
    for x in w:
        if len(lines[-1])+len(x)+1>n and lines[-1]: lines.append(x)
        else: lines[-1]=(lines[-1]+' '+x).strip()
    return lines[:3]
def draw(cols, note):
    o=[]; n=len(cols); W=1100; X0,G=10,8; CW=(W-2*X0-(n-1)*G)/n; Y0,BH,BG=40,94,8
    rows=max(len(c[1]) for c in cols); H=Y0+rows*(BH+BG)+36; N=int(CW/6.3)
    o.append(f'<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="12">')
    o.append('<style>.live{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.5}.cohort{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.4;stroke-dasharray:5 3}.setting{fill:#f1f7ee;stroke:#5a8a3a;stroke-width:1.4;stroke-dasharray:5 3}.deployed{fill:#f4f4f4;stroke:#777;stroke-width:1.3;stroke-dasharray:2 3}.off{fill:#fff;stroke:#bbb;stroke-width:1}.t{fill:#111}.offt{fill:#888}.e{fill:#333;font-size:10.5;font-style:italic}.s{fill:#777;font-size:9.5}.h{font-weight:700;font-size:12;fill:#444}</style>')
    for c,(title,items) in enumerate(cols):
        x=X0+c*(CW+G); cx=x+CW/2
        o.append(f'<text class="h" x="{cx:.0f}" y="26" text-anchor="middle">{esc(title)}</text>')
        for r,(st,name,eg,how,href,src) in enumerate(items):
            y=Y0+r*(BH+BG); tc='offt' if st=='off' else 't'
            ex=''.join(f'<text class="e" x="{cx:.0f}" y="{y+36+i*13}" text-anchor="middle">{esc(l)}</text>' for i,l in enumerate(wrap(eg,N)))
            o.append(f'<a href="{href}"><title>{esc(how+" · "+src)}</title><rect class="{st}" x="{x:.0f}" y="{y}" width="{CW:.0f}" height="{BH}" rx="8"/><text class="{tc}" x="{cx:.0f}" y="{y+18}" text-anchor="middle" font-weight="600">{esc(name)}</text>{ex}<text class="s" x="{cx:.0f}" y="{y+BH-9}" text-anchor="middle">{esc(how)}</text></a>')
    o.append(f'<text class="s" x="{X0}" y="{H-12}">{esc(note)}</text>')
    o.append('</svg></div>'); return ''.join(o)

LEGEND='Blue = live · Amber dashed = flag cohort · Green dashed = per org or tenant (state not in code) · White = off in prod · Click: tech · Hover: source'
if __name__=='__main__':
    which=sys.argv[1] if len(sys.argv)>1 else 'titanlens'
    if which=='titanlens': print(draw(TITANLENS, LEGEND))
    elif which=='atlas2':
        from f1_atlas_v2 import ATLAS_V2
        print(draw(ATLAS_V2, LEGEND))
    else:
        from f1_atlas import ATLAS
        print(draw(ATLAS, LEGEND))
