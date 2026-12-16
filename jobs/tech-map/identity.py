G='#/brain/st-tech/glossary#'
ENV='k8s-prod-v2@63fd004 prod-wus2/servicetitan/go/instances/go/envs/base.env'
TS='ium-token-server@240ac19'
o=[]
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def box(x,y,w,h,t,sub,cls,term,src,bold=False):
    cx=x+w/2; ty=y+h/2-3; fw=' font-weight="600"' if bold else ''
    s=f'<title>{esc(src)}</title><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="7"/><text class="t" x="{cx}" y="{ty}" text-anchor="middle"{fw}>{esc(t)}</text><text class="s" x="{cx}" y="{ty+15}" text-anchor="middle">{esc(sub)}</text>'
    o.append(f'<a href="{G}{term}">{s}</a>' if term else f'<g>{s}</g>')
def ln(d,src): o.append(f'<path class="ln" d="{d}"><title>{esc(src)}</title></path>')
def lab(x,y,t,a='start'): o.append(f'<text class="lab" x="{x}" y="{y}" text-anchor="{a}">{esc(t)}</text>')
o.append('<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 420" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="ar2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.box{fill:#fff;stroke:#444;stroke-width:1.2}.idn{fill:#eef7ee;stroke:#3c7a3c;stroke-width:1.5}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.6}.ext{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.t{fill:#111}.s{fill:#666;font-size:11}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#ar2)}.lab{fill:#8a5a10;font-size:11}</style>')
box(20,40,130,46,'User','browser · mobile','user',None,'k8s-prod-v2@63fd004 servicetitan-router/go-wus2-v2/web.yaml')
box(190,40,140,46,'ST router','reads st_tenant','box','st-router','k8s-prod-v2@63fd004 servicetitan-router/go-wus2-v2/web.yaml')
box(370,40,160,46,'go','OIDC client · sets cookies','box','go',ENV+' (TokenServer__Authority)',True)
box(600,40,190,46,'Token server','login.servicetitan.com','idn','token-server',ENV+'; runs in monolith cluster, namespace login-go',True)
box(840,20,150,40,'Identity Directory','Platz SG ium','idn','identity-directory',TS+' src/TokenServer/IdentityDirectoryApi; '+ENV+' (IdentityDirectory__BaseUrl)')
box(840,72,150,40,'MFA provider','SMS (Twilio) · TOTP','idn','mfa-provider',TS+' src/TokenServer/MfaProviderApi; ium-mfa-provider@7567ecd src/App/*Totp*')
box(840,124,150,40,'External IdPs','Okta · Entra · Ent. Hub','ext','external-idps',TS+' src/TokenServer.OktaClient, Configuration/MicrosoftEntraOptions.cs, EnterpriseHubIdentityServerOptions.cs')
ln('M150,63 H188','k8s-prod-v2@63fd004 web.yaml')
ln('M330,63 H368','k8s-prod-v2@63fd004 web.yaml')
ln('M530,63 H598',ENV+' (TokenServer__Authority, TokenServerUrl)'); lab(564,56,'OIDC login','middle')
ln('M790,52 H838',TS+' IdentityDirectoryApi')
ln('M790,63 H815 V92 H838',TS+' MfaProviderApi')
ln('M790,74 H805 V144 H838',TS+' OktaClient, Entra, Enterprise Hub options')
ln('M450,40 V10 H915 V18',ENV+' (IdentityDirectory__BaseUrl)'); lab(560,8,'go also looks people up directly','start')
box(600,210,190,46,'BFF gateway','monolith cluster · login-go','idn','bff-gateway','ium-bff-gateway@cc3a1b2; '+ENV+' (BffProxy__BffGatewayHost)')
ln('M450,86 V233 H598',ENV+' (BffProxy__Enable, BffProxy__BffGatewayHost)'); lab(460,225,'/bffproxy','start')
ln('M695,208 V88','ium-bff-gateway@cc3a1b2 src/App/Services/TokenExchangeFeature.cs → {authority}/connect/token'); lab(700,170,'token exchange','start')
ln('M640,256 V300 H560 V318','ium-identity-config@956f951 config/go/bffproxy/ti-assist.yaml'); lab(645,290,'forwards to AIS + ~30 services','start')
box(370,320,230,52,'AIS · agent-runtime','trust login.servicetitan.com','ai','ais','assist-interaction-service@c4af073 src/Host.Web/appsettings.Production.json; agentos@f616613 agent-runtime/src/auth/account_service.py',True)
box(660,320,150,52,'Account Service','Platz SG account','idn','account-service','assist-interaction-service@c4af073 appsettings.Production.json (AccountServiceSettings); agentos@f616613 account_service.py',True)
box(840,320,150,52,'AuthZ','permissions (GUM)','idn','authz','account-service@dfffc26 src/api/GlobalUserManagement/Auth/Authz*.cs',True)
ln('M260,86 V346 H368','k8s-prod-v2@63fd004 web.yaml /api/assist-interaction-service → AIS'); lab(265,300,'chat stream','start')
ln('M600,346 H658','agentos@f616613 agent-runtime/src/auth/account_service.py (user bearer); AIS AccountServiceSettings'); lab(629,314,"user's token",'middle')
ln('M810,346 H838','account-service@dfffc26 GlobalUserManagement/Auth/Authz*.cs; Host.Worker.StCoreApp.Import/AuthZChangeEvent*'); lab(824,394,'checks + change events','middle')
o.append('<text class="s" x="20" y="414">Green = identity (IUM / GUM) · Blue = AI area · Dashed = outside ST · Only code-verified pieces drawn · Hover for source · Click for glossary</text></svg></div>')
print(''.join(o))
