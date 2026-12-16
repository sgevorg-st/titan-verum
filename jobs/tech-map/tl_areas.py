# Groups titan-lens import-graph units into the capability areas drawn on L3 · TitanLens, and counts area→area imports.
# python3 jobs/tech-map/tl_graph.py /tmp/g.json && python3 jobs/tech-map/tl_areas.py /tmp/g.json
import json,collections,sys
d=json.load(open(sys.argv[1]))  # output of tl_graph.py
A={
 'web':['app:(app)','app:shared','app:root','app:login','app:invite','app:forgot-password','app:reset-password','app:error','app:signin-oidc','app:print','lib:ui','lib:nav','lib:theme','lib:home','lib:i18n','lib:personalization','lib:help','src:components','src:hooks','src:stores','src:contexts'],
 'admin':['app:(platform)'],
 'mobile':['app:(mobile)','lib:mobile','lib:offline'],
 'embed':['pkg:embed-core','pkg:embed-react','pkg:embed-sdk','lib:embed','app:embed'],
 'api':['lib:api','lib:http','lib:validation'],
 'headless':['lib:mcp','lib:mcp-server','api:mcp','api:agent','api:v1'],
 'ai':['lib:ai','pkg:agent-runtime','pkg:nl-query','pkg:intent-engine','lib:chat','lib:atlas','lib:insights','lib:companion','pkg:companion','lib:memory','lib:goals','lib:intent-adapters','lib:nl-query-adapters','lib:voice','lib:evals','lib:golden-eval','lib:context','lib:context-service','lib:company-facts','lib:warm-facts','lib:enrichments','lib:actions','lib:flows','lib:work'],
 'bi':['lib:dashboard','lib:dashboards','lib:reports','lib:report-books','lib:notebooks','lib:explore','lib:viz','lib:widgets','lib:scenarios','lib:whatif','lib:tv','lib:share','lib:export','lib:publish','lib:number-reports','lib:maps','lib:artifacts','lib:upload','lib:trash','lib:search'],
 'semantic':['lib:metrics','lib:metrics-api','lib:governance','lib:modeling','lib:semantic-import','lib:entities','lib:parameters','lib:warehouse-dictionary','lib:dbt-export','lib:groupings','lib:thresholds','lib:org-nodes','lib:teams','lib:promotion'],
 'query':['lib:query','lib:sql','lib:datasources','lib:snowflake','lib:cache','lib:cache-epoch','lib:tenantdata','lib:saved-queries','lib:saved-query-api','lib:freshness','lib:prewarm','lib:tableau','lib:dpdm'],
 'delivery':['lib:delivery','lib:subscriptions','lib:schedules','lib:email','lib:notifications','lib:alerts','lib:monitors','lib:mailbox'],
 'core':['lib:auth','lib:tenants','lib:platform','lib:db','lib:audit','lib:audit-lazy','lib:config','lib:logger','lib:security','lib:rate-limit','lib:bus','lib:secrets','lib:telemetry','lib:tracing','lib:usage','lib:costs','lib:redis','lib:errors','lib:delegated-auth','lib:idp-mapping','lib:storage','lib:concurrency','lib:lru','lib:types','lib:util','lib:utils','lib:format','lib:dates','lib:constants','lib:timezone','lib:detached-work','lib:seed','lib:troubleshooting','lib:analytics','lib:tier-escalation'],
}
m={u:a for a,us in A.items() for u in us}
def area(u):
    if u in m: return m[u]
    if u.startswith('api:'): return 'routes'
    return None
files=collections.Counter(); un=collections.Counter()
for u,n in d['files'].items():
    a=area(u); 
    if a: files[a]+=n
    else: un[u]+=n
E=collections.Counter()
for k,n in d['edges'].items():
    a,b=k.split('|'); x,y=area(a),area(b)
    if x and y and x!=y: E[(x,y)]+=n
print('files per area',dict(files)); print('unassigned',un.most_common(40))
for (x,y),n in E.most_common(60): print(f'{x:9}->{y:9} {n}')
