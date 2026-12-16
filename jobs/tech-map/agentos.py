# L3 · agentos: what's inside, and how one turn runs. Boxes = services, sidecars, sandboxes, stores, providers. Prod settings only.
A='agentos@996d227'; H=A+' .iac/tf/modules/stamp/helm-release.tf (prod block)'
G='#/brain/st-tech/glossary#'; o=[]
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,t,sub,cls,src,href=None,bold=False):
    cx=x+w/2; ty=y+h/2+(-3 if sub else 5); fw=' font-weight="600"' if bold else ''
    a=f'<a href="{href}">' if href else '<g>'
    s=f'{a}<title>{esc(src)}</title><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/><text class="t" x="{cx}" y="{ty}" text-anchor="middle"{fw}>{esc(t)}</text>'
    if sub: s+=f'<text class="s" x="{cx}" y="{ty+15}" text-anchor="middle">{esc(sub)}</text>'
    o.append(s+('</a>' if href else '</g>'))
def ln(d,src): o.append(f'<path class="ln" d="{d}"><title>{esc(src)}</title></path>')
def lab(x,y,t,a='start',cls='lab'): o.append(f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>')
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 700" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="arao" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.plat{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.off{fill:#fff;stroke:#bbb;stroke-dasharray:2 3}.edge{fill:#f7f3ea;stroke:#b9a27a;stroke-dasharray:6 4}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:14;fill:#222}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#arao)}.lab{fill:#8a5a10;font-size:11}.bus{stroke:#555;stroke-width:1.3;fill:none}</style>')
# 1 callers + content in
lab(20,16,'1 · Who calls agentos','start','h')
box(20,24,200,48,'AIS (Atlas)','chat turns · SSE','plat','assist-interaction-service@c4af073 SseAssistantRequestProtocol → POST /v1/process',G+'ais')
box(240,24,170,48,'AutomationHub','automation turns','plat',A+' agent-runtime/src/api/routes/process.py (skills targeting, non-chat callers)')
box(430,24,150,48,'VIS (voice)','voice turns','plat',A+' agent-runtime/src/api/routes/process.py; voice-interaction-service@997df88 README.md',G+'vis')
box(820,24,260,48,'agentos-plugins → Hydrate','GitHub workflow loads skills','plat','agentos-plugins@efd3554 .github/workflows/deploy.yaml (runs in-cluster, writes to context-engine)')
# 2 agent-runtime pod
o.append('<rect class="edge" x="10" y="96" width="790" height="96" rx="10"/>'); lab(20,113,'2 · agent-runtime pod','start','h')
box(20,122,300,60,'agent-runtime API','JWT · sessions · admit turn · SSE out','ai',A+' agent-runtime/src/api/routes/process.py post_process; api/middleware/jwt.py; orchestration/turn_runner.py',G+'agent-runtime',True)
box(350,122,200,60,'sa-adapter sidecar','localhost:8878 · to ShiftAgent','box',H+' SANDBOX_CLUSTER__REMOTE_ENDPOINT; '+A+' sa-adapter/README.md')
box(580,122,210,60,'Local forked cell','fallback · ≤8 per pod','box',H+' SANDBOX_CLUSTER__CAPACITY_FALLBACK_MAX_CELLS = 8')
# 3 where the turn runs
lab(20,226,'3 · Where the turn runs','start','h')
box(20,234,300,56,'AKS Kata sandbox','tenants pinned to aks · substrate-adapter','plat',A+' .iac/tf/stamp.tf sandbox_prod_gate_level = 3; agent-runtime/substrate-adapter',G+'agent-cells')
box(350,234,210,56,'ShiftAgent','default lane · TitanBot infra','plat',H+' TENANT_CONFIG__DEFAULT_RUNTIME = remote; SHIFTAGENT_BASE_URL https://sa-api.westus2-01.prod.prod.titanbot.srv.servicetitan.com (line 1459)',G+'shiftagent')
box(620,234,460,56,'agentos cell: Claude Agent SDK','ROLE.md + memory + role’s skills · ≤100 steps · skill-scoped tools','ai',A+' agent-runtime/src/cell_runtime/harness/provisioning.py; harness/adapters/claude_agent_sdk/adapter.py; agent-runtime/sandbox-environment/Dockerfile; '+H+' TOOLS__SKILL_SCOPED = true',G+'agent-cells',True)
# 4 content and memory
o.append('<rect class="edge" x="10" y="318" width="1080" height="92" rx="10"/>'); lab(20,335,'4 · Content and memory','start','h')
box(20,344,250,56,'TitanRecall','memory service · off in prod','off',A+' .iac/tf/stamp.tf titanrecall_stamp_gate_level_by_env prod = 0')
box(300,344,240,56,'MongoDB Atlas','skills · agents · memory · traces','box',A+' context-engine/src/App/Agents/Persistence/MongoAgentStore.cs; agent-runtime/src/audit/writer.py (traces)',G+'mongodb-atlas',True)
box(600,344,480,56,'context-engine (.NET)','skills · ROLE/USER/MEMORY files · agents · signals · vector search','ai',A+' context-engine/src/App (Skills, Agents, Context); Skills/Search/SkillSearchService.cs (Voyage embeddings)',G+'context-engine',True)
# 5 what a turn calls
lab(20,444,'5 · What a turn calls','start','h')
box(20,452,200,56,'ST AI gateway','prod/chat-model','plat',H+' MODEL__BASE_URL https://ai-gateway.servicetitan.com; MODEL__NAME prod/chat-model; agent-runtime/src/llm/gateway/truefoundry.py',G+'ai-gateway')
box(240,452,200,56,'Tool Hub','MCP · Automation Hub actions','plat',H+' TOOL_HUB__BASE_URL; TOOL_HUB__AUTH_MODE = forward (user token)',G+'tool-hub')
box(460,452,200,56,'TitanLens Answer API','query_titanlens · 120s','plat',H+' TITANLENS__ENDPOINT_URL; '+A+' agent-runtime/src/tools/titanlens.py','#/brain/st-tech/l3-titanlens')
box(680,452,190,56,'Snowflake','query_snowflake · 200 rows','plat',H+' SNOWFLAKE__ROW_CAP = 200; '+A+' agent-runtime/src/tools/snowflake.py',G+'snowflake')
box(890,452,190,56,'ST services','ARS · support KB · ThoughtSpot','plat',H+' SUPPORT_KB__URL; platformization proxy; '+A+' agent-runtime/src/tools/',G+'platformization-proxy')
# 6 records
lab(20,546,'6 · What it writes back','start','h')
box(30,554,250,52,'AIS REST','recommendations · artifacts · status','plat',H+' ASSIST_INTERACTION__BASE_URL; '+A+' agent-runtime/src/tools/assist_interaction/',G+'ais')
box(300,554,200,52,'LangSmith','project agentos-prod','plat',H+' LANGSMITH_PROJECT = agentos-prod',G+'langsmith')
box(520,554,260,52,'Audit trail + user memory','Mongo traces · POST /v1/memory','box',H+' AUDIT__ENABLED = true; '+A+' agent-runtime/src/audit/writer.py')
def bus(d): o.append(f'<path class="bus" d="{d}"/>')
# lines
ln('M120,72 V120','POST /v1/process (SSE back)'); lab(126,86,'POST /v1/process')
ln('M325,72 V90 H230 V120','POST /v1/process')
ln('M505,72 V94 H280 V120','POST /v1/process')
ln('M320,152 H348',A+' cell_runtime/remote/client.py RemoteCellClient → POST /turn')
ln('M550,152 H578','capacity fallback'); lab(564,146,'full','middle')
ln('M170,182 V232',A+' substrate-adapter lane (tenants pinned aks)')
ln('M450,182 V232',A+' sa-adapter → ShiftAgent Integration API')
ln('M685,182 V232','local fallback runs the same harness')
ln('M560,262 H618','runs the cell image')
ln('M950,72 V86 H1094 V330 H1000 V342','agentos-plugins deploy.yaml → context-engine (in-cluster)'); lab(1088,100,'skills in','end')
ln('M880,290 V342',A+' provisioning.py: POST /v1/skills/search, /v1/context/search (skipSimilarity)'); lab(886,316,'loads role, memory, skills')
ln('M598,372 H542','reads and writes')
bus('M640,290 V304 H285 V424'); bus('M120,424 H985')
for x in (120,340,560,775,985): ln(f'M{x},424 V450','model and tool calls from the cell')
lab(292,418,'calls')
bus('M20,170 H14 V530 H650')
for x in (150,400,650): ln(f'M{x},530 V552','written by agent-runtime and the cell')
lab(20,544,'')
o.append('<text class="s" x="10" y="640">Blue = agentos services · Dashed = outside agentos · Dotted = off in prod · Arrows point from caller → callee · Hover for source</text>')
o.append('</svg></div>')
print(''.join(o))
