# L3 · agentos: what's inside, and how one turn runs. Boxes = services, sidecars, sandboxes, stores, providers. Prod settings only.
A='agentos@996d227'; H=A+' .iac/tf/modules/stamp/helm-release.tf (prod block)'
# ToolHub tool path, verified 2026-12-16 on fresh default branches
A2='agentos@b60aa7fc57'; AR2=A2+' agent-runtime/src/'; H2=A2+' .iac/tf/modules/stamp/helm-release.tf'; TH='tool-hub@b5d47aeb3b'
AHC='automation-hub-config@6d5be2b908 (develop)'; AIS2='assist-interaction-service@f3f8ebedd2'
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
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 820" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="arao" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.plat{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.off{fill:#fff;stroke:#bbb;stroke-dasharray:2 3}.edge{fill:#f7f3ea;stroke:#b9a27a;stroke-dasharray:6 4}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:14;fill:#222}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#arao)}.lab{fill:#8a5a10;font-size:11}.bus{stroke:#555;stroke-width:1.3;fill:none}</style>')
# 1 callers + content in
lab(20,16,'1 · Who calls agentos','start','h')
box(20,24,200,48,'AIS (Atlas)','chat turns · SSE','plat','assist-interaction-service@c4af073 SseAssistantRequestProtocol → POST /v1/process',G+'ais')
box(240,24,170,48,'Automation Hub','headless turns via AIS','plat',AHC+' seeds/Actions/agent-os/trigger-agent-os-v1.0.0.json:9 (POST AIS v1.0/automation); '+AIS2+' src/Host.Web/Controllers/AutomationController.cs:18-35 (queues the turn, forwards to agentOS); '+AR2+'api/envelope.py:113-131 (correlationId from Automation Hub)',G+'automation-hub')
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
box(240,452,200,56,'ToolHub','MCP · Automation Hub actions','plat',H2+':1092-1096 prod TOOL_HUB__BASE_URL, TOOL_HUB__AUTH_MODE = shadow (stage :595 shadow, qa :258 exchange); path in section 7',G+'tool-hub')
box(460,452,200,56,'TitanLens Answer API','query_titanlens · read-only · 120s','plat',H+' TITANLENS__ENDPOINT_URL; '+A+' agent-runtime/src/tools/titanlens.py; titan-lens@ae59384b45 src/lib/ai/answer-api/run.ts:1225 (readOnly: true), src/lib/ai/agent/tools/registry.ts:1495-1497 (read and telemetry tools only)','#/brain/st-tech/l3-titanlens')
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
ln('M240,48 H222',AHC+' trigger-agent-os → AIS POST v1/automation')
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
# 7 the ToolHub tool path, one call
lab(20,640,'7 · One ToolHub call: skill pin → ToolHub → Automation Hub','start','h')
STEPS=[('Skill pins','toolhub:ref: in allowed-tools','agentos-plugins@de72620fe9: 179 refs in 74 SKILL.md, all automation_hub://; '+AR2+'content_loaders/context_loader.py:622 (_inject_toolhub_catalog), toolhub_manifest.py:1-12','box'),
       ('Discovery scope','X-ToolHub-Tool-Allowlist',AR2+'content_loaders/toolhub_scope.py:20-32 (union of pins; toolhub:* = no header); tool_hub_client.py:1303','box'),
       ('Governance check','GUM grant × permission map',AR2+'cell_runtime/harness/toolhub_tools.py:1-14; governance/tool_permission_map.baseline.yaml:1-61 (7 namespace rules); governance/grant_resolution.py:1-15 (grant only in shadow/enforce); config/settings.py:3672 (default audit)','box'),
       ('Approval park','hitl-tools · execute_tool',AR2+'cell_runtime/harness/tool_policy.py:125-133 (harness-gated), 1357-1385 (hitl-tools may name catalog tools); park_time_governance.py:1-12 (uncovered call refused before park)','box'),
       ('ToolHub execute_tool','user bearer · idempotency key',AR2+'content_loaders/tool_hub_client.py:1660 (execute_tool); orchestration/tool_hub_auth.py:1-17 (forward | shadow | exchange); '+TH+' src/ToolHub.Mcp/MetaTools/ExecuteToolMetaTool.cs:27','plat'),
       ('Automation Hub action','POST /actions/{id}/execute',TH+' src/ToolHub.Execution/Adapters/AutomationHub/AutomationHubExecutionAdapter.cs:20 (api-version 2.0), :233 (OBO token from IUM token server)','plat')]
for i,(t,sub,src,cls) in enumerate(STEPS):
    x=20+i*178; box(x,650,165,56,t,sub,cls,src,G+'tool-hub' if t.startswith('ToolHub') else (G+'automation-hub' if t.startswith('Automation') else None))
    if i: ln(f'M{x-13},678 H{x-2}','next step')
o.append('<text class="s" x="20" y="730">'+esc('ToolHub bearer per env (TOOL_HUB__AUTH_MODE): qa exchange (RFC 8693 at the IUM ring that issued the user JWT) · stage, prod shadow (forwards the user JWT, exchanges in the background)')+'<title>'+esc(H2+':237-241, 258 (qa), 595 (stage), 1094 (prod); '+AR2+'auth/ium_token_exchange.py:1-17')+'</title></text>')
o.append('<text class="s" x="20" y="746">'+esc('Governance mode default audit: every call is recorded, nothing denied; not set in .iac (shadow and enforce also resolve the GUM grant from Account Service)')+'<title>'+esc(AR2+'config/settings.py:3672-3693; governance/grant_resolution.py:1-15; auth/account_service_grants.py:1-16')+'</title></text>')
o.append('<text class="s" x="10" y="790">Blue = agentos services · Dashed = outside agentos · Dotted = off in prod · Arrows point from caller → callee · Hover for source</text>')
o.append('</svg></div>')
print(''.join(o))
