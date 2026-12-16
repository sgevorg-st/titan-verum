o=[]; L1='#/brain/st-tech/l1-platforms'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,t,sub,cls,href,src,bold=True):
    cx=x+w/2; ty=y+h/2-3; fw=' font-weight="600"' if bold else ''
    s=f'<title>{esc(src)}</title><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/><text class="t" x="{cx}" y="{ty}" text-anchor="middle"{fw}>{esc(t)}</text><text class="s" x="{cx}" y="{ty+15}" text-anchor="middle">{esc(sub)}</text>'
    o.append(f'<a href="{href}">{s}</a>' if href else f'<g>{s}</g>')
def ln(d,src): o.append(f'<path class="ln" d="{d}"><title>{esc(src)}</title></path>')
def lab(x,y,t,a='start'): o.append(f'<text class="lab" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>')
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 440" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="a0" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.prod{fill:#fff;stroke:#444;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.7}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.ext{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:13;fill:#444}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#a0)}.lab{fill:#8a5a10;font-size:11}</style>')
o.append('<text class="h" x="10" y="16">Users</text><text class="h" x="10" y="140">Products</text>')
K='k8s-prod-v2@63fd004'
for x,w,t,s,src in [(20,130,'Office staff','web app',K+' web.yaml'),(165,130,'Technicians','mobile apps','ium-identity-config@956f951 config/go/clients/mobile.yaml'),(310,130,'Integrators','partners · developers','public-api-config-prod@891fbce gateways.yaml'),(455,150,'Multi-company owners','Enterprise Hub','ium-identity-config bffproxy/ti-assist.yaml (EnterpriseHub client)'),(690,130,'Aspire users','',K+' standalone gateway hosts *.go.youraspire.com'),(840,140,'FieldRoutes users','',K+' standalone gateway hosts *.go.fieldroutes.com')]:
    box(x,26,w,44,t,s,'user',None,src,False)
box(20,150,275,54,'ServiceTitan','go · web + mobile apps · ~30 Platz modules','prod',L1+'#p-servicetitan',K+' prod-wus2/servicetitan/go/; ium-identity-config clients/mobile.yaml')
box(310,150,130,54,'Public API','api.servicetitan.io','prod',L1+'#p-publicapi','public-api-config-prod@891fbce gateways.yaml')
box(455,150,150,54,'Enterprise Hub','multi-company view','prod',L1+'#p-eh','AIS appsettings.Production.json (external-gateway.enterprise-hub-go); ium-identity-config bffproxy EH routes')
box(690,150,130,54,'Aspire','acquired · own stack','ext',None,K+' api-gateway.yaml partner hosts')
box(840,150,140,54,'FieldRoutes','acquired · own stack','ext',None,K+' api-gateway.yaml partner hosts')
box(20,300,275,60,'Atlas','AI assistant · 30 live assistants','ai',L1+'#p-atlas','ti-assist-fe@bb6b551 (panel in web app); assistants-registry@42f827a (41 registered, 30 on in prod, 18 of them on agentos); AIS AssistantService.cs')
box(330,300,200,60,'TitanLens','BI · ServiceTitan + Aspire orgs','ai',L1+'#p-titanlens','titan-lens@59e3379 .iac/environments.yaml prod stamps wus2-st01 (org st), wus2-asp01 (org asp)')
box(690,300,290,60,'Marketing Pro · Fleet Pro','ST-built products for all three companies','prod',L1+'#p-mkfleet',K+' apps/standalone-identity-provider/go/api-gateway.yaml hosts')
# users -> products
for x in (85,230): ln(f'M{x},70 V148',K+' web.yaml')
ln('M375,70 V148','public-api-config-prod gateways.yaml')
ln('M530,70 V148','ium-identity-config EnterpriseHub client')
ln('M755,70 V148','standalone gateway partner hosts'); ln('M910,70 V148','standalone gateway partner hosts')
ln('M310,190 H297','public-api-config-prod: APIM → api.servicetitan.com → go api'); 
# products -> products
ln('M110,204 V298','ti-assist-fe: Atlas panel inside the web app (axios.store.ts /bffproxy)'); lab(116,255,'Atlas panel in the web app')
ln('M530,204 V250 H240 V298','ium-identity-config bffproxy/ti-assist.yaml AssistInteractionService_EH'); lab(390,244,'Atlas for Enterprise Hub','middle')
ln('M295,330 H328','agentos@f616613 .iac/tf/modules/stamp/helm-release.tf prod TITANLENS__ENDPOINT_URL (query_titanlens)'); lab(312,322,'asks','middle')
ln('M250,204 V225 H430 V298','titan-lens prod stamp wus2-st01 (org st)'); lab(440,268,'ST org','start')
ln('M755,204 V280 H480 V298','titan-lens prod stamp wus2-asp01 (org asp)'); lab(600,276,'Aspire org','middle')
ln('M200,204 V215 H720 V298',K+' api-gateway.yaml (ST partner)')
ln('M790,204 V298',K+' api-gateway.yaml (Aspire hosts)'); ln('M910,204 V298',K+' api-gateway.yaml (FieldRoutes hosts)')
lab(796,252,'via standalone gateway')
o.append('<text class="s" x="10" y="400">Blue = AI-team products · Dashed = acquired companies (own stacks) · Click a box to see its pieces on L1 · Hover for source</text>')
o.append('</svg></div>')
print(''.join(o))
