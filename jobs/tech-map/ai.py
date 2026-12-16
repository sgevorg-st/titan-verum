# L2 · AI area. Boxes = services; thin Data band = stores shared inside the area or crossing its edge.
AO='agentos@f616613'; HR=AO+' .iac/tf/modules/stamp/helm-release.tf (prod)'; TL='titan-lens@59e3379'; AIS='assist-interaction-service@c4af073'
REG='assistants-registry@42f827a assistants/ (prod endpoints)'; K='k8s-prod-v2@63fd004'
# ToolHub + Automation Hub, verified 2026-12-16 on fresh default branches
AO2='agentos@b60aa7fc57'; HR2=AO2+' .iac/tf/modules/stamp/helm-release.tf'; TH='tool-hub@b5d47aeb3b'; AH='automation-hub@93c5e8daf0'
AHC='automation-hub-config@6d5be2b908 (develop)'; AIS2='assist-interaction-service@f3f8ebedd2'; K2='k8s-prod-v2@5612e7b213'
TL2='titan-lens@ae59384b45'; IC2='ium-identity-config@1bae6f744e'
G='#/brain/st-tech/glossary#'; o=[]
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,t,sub,cls,term,src,p,bold=False):
    cx=x+w/2; ty=y+h/2+(-3 if sub else 5); fw=' font-weight="600"' if bold else ''
    href=term if term.startswith('#') else G+term
    s=f'<a href="{href}" data-p="{p}"><title>{esc(src)}</title><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/><text class="t" x="{cx}" y="{ty}" text-anchor="middle"{fw}>{esc(t)}</text>'
    if sub: s+=f'<text class="s" x="{cx}" y="{ty+15}" text-anchor="middle">{esc(sub)}</text>'
    o.append(s+'</a>')
def ln(d,src,p,dev=False): o.append(f'<path class="ln{" dev" if dev else ""}" data-p="{p}" d="{d}"><title>{esc(src)}</title></path>')
def lab(x,y,t,p,a='start'): o.append(f'<text class="lab" data-p="{p}" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>')
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" data-lens="atlas:Atlas,titanlens:TitanLens" viewBox="0 0 1100 650" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="arai" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.plat{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.edge{fill:#f7f3ea;stroke:#b9a27a;stroke-dasharray:6 4}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:14;fill:#222}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#arai)}.dev{stroke-dasharray:2 3}.lab{fill:#8a5a10;font-size:11}</style>')
o.append('<text class="h" x="20" y="20">Callers</text>')
box(20,30,200,44,'Atlas panel · ti-assist-fe','in the go web app','ai','ais','ti-assist-fe@bb6b551 packages/ti-assist/src/stores/axios.store.ts, signalr.store.ts','atlas',True)
o.append('<g data-p="titanlens"><rect class="user" x="700" y="30" width="180" height="44" rx="7"/><text class="t" x="790" y="49" text-anchor="middle">Office staff · Aspire users</text><text class="s" x="790" y="65" text-anchor="middle">TitanLens web app</text></g>')
box(900,30,180,44,'Max Workspace API','reads TitanLens metrics','box','#/brain/st-tech/l2-ai',K2+' prod-wus2/apps/max-workspace/go/workspace-api.yaml:147-151 (RemoteServices__TitanLensMetrics__BaseUrl, POST /api/v1/metrics/values, user token)','titanlens')
o.append('<text class="h" x="20" y="122">Services</text>')
box(20,130,160,52,'AIS','Atlas API · router','ai','#/brain/st-tech/l3-ais',AIS+' src/App/Services/AssistantService.cs; '+REG,'atlas',True)
box(250,130,170,52,'agent-runtime','agentos · runs agent turns','ai','agent-runtime',HR,'atlas',True)
box(480,130,150,52,'Context Engine','skills · context','ai','context-engine',AO+' .iac/tf/stamp.tf (context-engine.skynet:5000)','atlas',True)
box(760,130,200,52,'titan-lens','web · worker · tick','ai','#/brain/st-tech/l3-titanlens',TL+' .iac/helm/web/','titanlens atlas',True)
box(20,240,160,48,'Other assistants','~16 back ends','plat','assistants-registry',REG,'atlas')
box(215,240,115,48,'Agent cells','sandboxed turns','box','agent-cells',AO+' .iac/tf/modules/stamp/sandbox.tf; '+HR+' (SANDBOX_CLUSTER__*)','atlas')
box(345,240,120,48,'ToolHub','MCP gateway','box','tool-hub',TH+' src/ToolHub.Mcp/MetaTools/ (search_tools SearchToolsMetaTool.cs:42, execute_tool ExecuteToolMetaTool.cs:27); '+HR2+':1093 (prod TOOL_HUB__BASE_URL)','atlas',True)
box(480,240,170,48,'ST services','go · accounting · KB…','box','platformization-proxy',HR+' (CONSTRUCTION_DAILY_LOG, SERVICE_AGREEMENT, AR_INVOICE, SUPPORT_KB, THOUGHTSPOT via platformizationproxy); '+AH+' src/server/Domain/Catalog/Actions/ActionEntity.cs:29-36 (ServiceTitanCoreApi v2/v3, StInternalApi, Http actions)','atlas')
o.append('<text class="h" x="200" y="312">Model and tracing providers</text>')
box(200,320,180,46,'ST AI gateway','Front Door → ai-platform','plat','ai-gateway',HR+' (MODEL__BASE_URL ai-gateway.servicetitan.com); iac-terraform-workspaces@ab67efb terraform/ai-platform/prod/global/frontdoor/main.tf','atlas')
box(480,320,150,46,'LangSmith','traces','plat','langsmith',HR+' (LANGSMITH_PROJECT agentos-prod); '+TL+' .iac/tf/modules/stamp/main.tf','atlas titanlens')
box(760,320,150,46,'Anthropic API','direct, own keys','plat','ai-gateway',TL+' src/lib/ai/claude.ts; .iac/tf/modules/stamp/main.tf (ANTHROPIC_API_KEY)','titanlens')
box(200,400,250,44,'Automation Hub','schedules · events · action catalog','box','automation-hub',AH+' .iac/environments.yaml:21-23 (SG automation-hub); src/server/Domain/Automations/ActivityType.cs:17,27 (Trigger.Event, Trigger.Schedule)','atlas',True)
o.append(f'<rect class="edge" x="10" y="470" width="1080" height="112" rx="10"/><a href="{G}snowflake"><text class="h" x="20" y="487">Data</text></a><text class="s" x="62" y="487">stores shared inside the area or crossing its edge · private stores are on L3</text>')
box(20,500,180,48,'AIS Postgres','Atlas conversations','box','ais',AIS+' Directory.Packages.props (Npgsql); '+K+' prod-wus2/apps/debezium/atlas/debezium-connector-atlas-pgdb.yaml','atlas',True)
box(300,500,220,48,'MongoDB Atlas','skills · context · agents · vectors','plat','mongodb-atlas',AO+' .iac/helm/context-engine/values.yaml, .iac/helm/agent-runtime/values.yaml, .iac/tf/subscription.tf','atlas',True)
box(930,500,150,48,'Snowflake','see L1','plat','snowflake',TL+' .iac/tf/modules/stamp/main.tf; '+HR+' (SNOWFLAKE__*)','atlas titanlens',True)
# arrows
ln('M120,74 V128','ti-assist-fe@bb6b551 axios.store.ts (/bffproxy → BFF → AIS), signalr.store.ts (router → AIS)','atlas'); lab(126,104,'API via BFF · chat via router','atlas')
ln('M180,150 H248',REG+' (18 point at agentos-prod-prod-skynet)','atlas'); lab(185,144,'18 assistants','atlas')
ln('M100,182 V238',REG,'atlas')
ln('M420,150 H478',AO+' .iac/tf/stamp.tf sandbox_cell_context_engine_url','atlas')
ln('M380,130 V112 H860 V128',HR+' (TITANLENS__ENDPOINT_URL, wus2-st01 prod)','atlas titanlens'); lab(600,105,'query_titanlens','atlas titanlens','middle')
ln('M265,182 V238',AO+' .iac/tf/modules/stamp/sandbox.tf','atlas')
ln('M335,182 V210 H405 V238',AO2+' agent-runtime/src/content_loaders/tool_hub_client.py:1-23 (POST /mcp, user bearer); '+HR2+':1092-1094 (prod)','atlas')
ln('M405,182 V200 H565 V238',HR+' (platformizationproxy URLs)','atlas')
ln('M250,172 H205 V318',HR+' (MODEL__PROVIDER anthropic, MODEL__BASE_URL)','atlas')
ln('M420,176 H472 V300 H530 V318',HR+' (LANGSMITH_PROJECT)','atlas')
# agent → ToolHub → Automation Hub → ST APIs; Automation Hub → AIS → agentos
ln('M420,288 V398',TH+' src/ToolHub.Sync/Adapters/AutomationHub/AutomationHubOptions.cs:18 (sync /api/catalog/actions); src/ToolHub.Execution/Adapters/AutomationHub/AutomationHubExecutionAdapter.cs:20 (POST /actions/{id}/execute, OBO bearer)','atlas'); lab(414,384,'catalog sync · execute','atlas','end')
ln('M450,430 H645 V290',AH+' src/server/Domain/Catalog/Actions/ActionEntity.cs:29-36 (action configs: ServiceTitanCoreApi v2/v3, StInternalApi, Http)','atlas'); lab(548,424,'actions call ST APIs','atlas','middle')
ln('M200,422 H190 V196 H170 V184',AHC+' seeds/Actions/agent-os/trigger-agent-os-v1.0.0.json:9 (POST AIS v1.0/automation); '+AIS2+' src/Host.Web/Controllers/AutomationController.cs:18-35 (queues a headless turn)','atlas'); lab(186,300,'trigger-agent-os','atlas','end'); lab(186,313,'9 automations','atlas','end')
ln('M770,182 V225 H440 V238',TL2+' src/lib/ai/actions/toolhub-adapter.ts:1-20 (kind toolhub gateways); '+IC2+' config/dev/clients/titan-lens.yaml:30-31 (ToolHub scopes on dev only)','titanlens',True); lab(712,220,'dev only','titanlens')
ln('M630,160 H660 V460 H500 V498',AO+' .iac/helm/context-engine/values.yaml (MongoDB__ConnectionString shared with agent-runtime)','atlas'); lab(664,280,'shared with agent-runtime','atlas')
ln('M300,130 V100 H690 V455 H1000 V498',HR+' (SNOWFLAKE__ROLE own role, TENANT_APP_DM, ROW_CAP 200)','atlas'); lab(694,250,'direct · own role','atlas')
ln('M790,74 V128','ium-identity-config@956f951 config/go/clients/titan-lens.yaml','titanlens')
ln('M940,74 V128',K2+' prod-wus2/apps/max-workspace/go/workspace-api.yaml:147-151','titanlens')
ln('M940,182 V498',TL+' .iac/tf/modules/stamp/main.tf (snowflake_access_mode tenant-guard)','titanlens'); lab(946,300,'tenant guard','titanlens')
ln('M880,182 V318',TL+' src/lib/ai/claude.ts','titanlens')
ln('M780,182 V300 H600 V318',TL+' .iac/tf/modules/stamp/main.tf (LangSmith)','titanlens')
ln('M20,168 H10 V524 H18',AIS+' Npgsql; debezium atlas connector (db assist_interaction)','atlas')
ln('M110,548 V567 H1010 V550',K+' prod-wus2/apps/debezium/atlas/debezium-connector-atlas-pgdb.yaml → Kafka → dp-lakehouse','atlas'); lab(560,578,'CDC copies conversations into Snowflake (Debezium → Kafka → lakehouse)','atlas','middle')
o.append('<text class="s" x="10" y="610">Blue = AI-team services · Dashed = platform or outside the area · Dotted arrow = dev only · Pick a product above to see its pieces · Hover for source</text>')
o.append('<text class="s" x="10" y="627">Order matches L0: Atlas left, TitanLens right. Identity (token exchange, Account Service) is on L2 Identity.</text>')
o.append('</svg></div>')
print(''.join(o))
