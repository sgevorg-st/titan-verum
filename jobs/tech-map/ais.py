# L3 · AIS: what's inside, how a message becomes a turn. Boxes = modules, queue, stores; outside AIS dashed. Verified 2026-12-16 on master.
S='assist-interaction-service@f3f8ebedd2 '; N='assist-interaction-service@b86a839736 '; W=S+'src/Host.Web/'; P=S+'src/App/'
A='agentos@7b3280f68e agent-runtime/src/'; AHC='automation-hub-config@6d5be2b908 (develop)'; FE='ti-assist-fe@bb6b551013 packages/ti-assist/src/stores/'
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
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 450" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="arais" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.plat{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.edge{fill:#f7f3ea;stroke:#b9a27a;stroke-dasharray:6 4}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:14;fill:#222}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#arais)}.lab{fill:#8a5a10;font-size:11}</style>')
# 1 callers
lab(20,16,'1 · Who calls AIS','start','h')
box(20,24,150,48,'Automation Hub','trigger-agent-os','plat',AHC+' seeds/Actions/agent-os/trigger-agent-os-v1.0.0.json:9,21-26 (POST v1.0/automation: instructions, skills, persona, interactionId)',G+'automation-hub')
box(185,24,170,48,'agentos','writes back','plat',A+'tools/ais/_client.py:283 (POST messages/{id}/artifacts); tools/assist_interaction/_client.py:81,85 (v2/guidance recommendations, observations)','#/brain/st-tech/l3-agentos')
box(370,24,330,48,'Atlas panel · ti-assist-fe','API via the BFF · live stream via SignalR','plat',FE+'axios.store.ts, signalr.store.ts',G+'ais')
# 2 inside AIS
o.append('<rect class="edge" x="10" y="92" width="1080" height="306" rx="10"/>'); lab(20,110,'2 · Inside AIS','start','h')
box(20,122,480,56,'REST API','messages · files · artifacts · interactions · automation · guidance · settings','ai',W+'Controllers/MessagesController.cs:15,28,52; AutomationController.cs:35,59; InteractionsController.cs:15; Controllers/Guidance/RecommendationsController.cs; '+N+'src/Host.Web/Controllers/FilesController.cs (v1/files upload, content, delete), UserSettingsController.cs (v1/me/settings)',None,True)
box(520,122,180,56,'InteractionHub','SignalR · pushes to panel','ai',W+'Hubs/InteractionHub.cs:23')
box(20,222,220,56,'Turn queue','in memory · 512 lanes · 5s','ai',P+'Services/AssistantTurnDispatcher.cs:87 (512 lanes), :91 (shed after 5s of backpressure), :101 (64 per lane), :165 (worker); Services/MessageService.cs:265 (enqueue)',None,True)
box(280,222,420,56,'Assistant pipeline','access rules → LLM pick (Azure OpenAI) or page match','ai',P+'Services/Pipeline/AssistantPipeline.cs:44; Pipeline/AccessRuleFilterStage.cs, SemanticSelectorStage.cs, UrlSelectorStage.cs; Services/AzurePromptBasedService.cs:19; '+W+'appsettings.Production.json:61-62 (SelectionStrategy Scoring)',None,True)
box(740,222,160,56,'Request protocols','SSE · REST · SignalR','ai',W+'Services/SseAssistantRequestProtocol.cs:49, RestAssistantRequestProtocol.cs:24, SignalRAssistantRequestProtocol.cs:14, LocalAssistantRequestProtocol.cs:21 (runs inside AIS)')
box(20,316,220,52,'Postgres','interactions · messages · guidance','box',S+'Directory.Packages.props:81 (Npgsql EF Core); src/App/Data',None,True)
box(280,316,150,52,'assistants-registry','git submodule · YAML','box',S+'.gitmodules (submodule pinned at assistants-registry@42f827a); '+P+'Services/AssistantConfigurationService.cs:87-102 (reads assistants/*.yaml from disk)','#/brain/st-product/f1-atlas')
box(450,316,250,52,'Access checks','LaunchDarkly · MetaDb · Account Service','plat',P+'Models/AccessRules.cs; src/OpenFeature (LaunchDarkly); '+W+'appsettings.Production.json:2-3 (Account Service), :16-18 (MetaDb via platformization proxy)',G+'account-service')
# 3 back ends
lab(920,210,'3 · Back ends','start','h')
box(920,222,160,40,'agentos','POST /v1/process · SSE','plat',W+'Services/SseAssistantRequestProtocol.cs:49; '+A+'api/routes/process.py','#/brain/st-tech/l3-agentos')
box(920,272,160,40,'Other assistants','REST · SignalR hubs','plat',W+'Services/RestAssistantRequestProtocol.cs:24, SignalRAssistantRequestProtocol.cs:14','#/brain/st-product/f1-atlas')
# lines
ln('M130,72 V120',W+'Controllers/AutomationController.cs:35,59 POST v1/automation')
ln('M270,72 V120',A+'tools/ais/_client.py:283; tools/assist_interaction/_client.py:81')
ln('M430,72 V120',FE+'axios.store.ts → /bffproxy/assist-interaction-service'); lab(436,86,'REST')
ln('M610,72 V120',FE+'signalr.store.ts → /hubs (pushes back)'); lab(616,86,'SignalR')
ln('M130,178 V220',P+'Services/MessageService.cs:265 EnqueueAsync'); lab(136,204,'saves, then enqueues')
ln('M20,160 H12 V342 H18',P+'Services/MessageService.cs:103 CreateMessageAsync (stores the message)')
ln('M240,250 H278','worker picks the assistant')
ln('M700,250 H738','chosen assistant’s protocol')
ln('M345,278 V314','reads assistants at start')
ln('M575,278 V314','flags, gates, permissions')
ln('M900,242 H918','SSE turn'); ln('M900,266 H906 V292 H918','REST or SignalR')
ln('M800,222 V200 H640 V180','pushes the answer to the panel'); lab(720,196,'pushes answers','middle')
ln('M820,278 V386 H130 V370','saves the answer'); lab(480,382,'saves the answer','middle')
o.append('<text class="s" x="10" y="430">Blue = AIS modules · Dashed = outside AIS · Arrows point from caller → callee · Hover for source</text>')
o.append('</svg></div>')
print(''.join(o))
