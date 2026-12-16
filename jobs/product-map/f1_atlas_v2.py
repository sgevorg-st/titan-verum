# F1 data, alternative layout: Atlas itself, then assistants grouped by who they serve (same order as F0 rows).
from f1_atlas import ATLAS, T, G, L2, R
B={n:b for _,col in ATLAS for b in col for n in [b[1]]}   # reuse boxes from the first layout by name
def box(name, **kw):
    st,n,eg,how,href,src=B[name]
    return (kw.get('st',st),kw.get('name',n),kw.get('eg',eg),kw.get('how',how),href,kw.get('src',src))
AO=G+'agent-runtime'
ATLAS_V2=[
 ('Panel + router',[box('Chat',eg='Ask in plain words or speak it; answer streams in'),box('Suggestions'),box('Cards · panels · MCP apps'),box('Acts in the page'),box('History · feedback'),
   box('Access rules'),box('Picks the assistant'),box('Stores the chat'),box('Guidance cards')]),
 ('Any-role assistants',[box('How-to support bot'),box('Global search'),box('Spotter charts'),box('Mute notifications'),box('agentos for everything'),box('Named agents'),box('Gen UI demos')]),
 ('Owner',[box('TitanBot · owner CoS'),
   ('cohort','agentos owner','“How is my business doing this month?”','flag agent-os-demo-owner',AO,R+'agentos_owner.yaml'),
   box('Financing optimizer')]),
 ('Office roles',[
   ('cohort','9 agentos office roles','Dispatcher: “Who can take an emergency call this afternoon?”','one flag per role',AO,R+'agentos_office_manager, customer_service_rep, dispatcher, ar_clerk, marketing, sales, agreement_coordinator, commercial_sales_ae, field_manager .yaml'),
   box('Capacity rules'),box('Marketing'),box('Sales performance'),box('Commercial prospecting'),box('Fleet'),
   ('off','Job assistant','“Does this customer have any outstanding balances?”','in-app helper · prod off',L2,R+'job_assistant.yaml')]),
 ('Field roles',[
   ('cohort','4 agentos technician roles','Service, maintenance, pest, pool. Tech: “What’s my next job and what should I know?”','one flag per role',AO,R+'agentos_field_technician, maintenance, pest_lawn_technician, pool_spa_maintenance_technician .yaml'),
   ('cohort','agentos foreman · PM','PM: “Find loose or misfiled documents on my projects”','one flag per role',AO,R+'agentos_foreman.yaml, agentos_project_manager.yaml'),
   box('HVAC field assist ×5'),
   ('off','Daily log · forms','Fill a daily log section; fill out an inspection form','in-app helpers · prod off',L2,R+'dailylog_assistant.yaml, forms_assist.yaml')]),
 ('Multi-company owner',[box('Contact center'),
   ('live','Also here','support bot, capacity rules and agentos assistants run in Enterprise Hub too','supportedApplications',L2,R+'*.yaml supportedApplications: enterpriseHub')]),
]
