# F1 data: Atlas capabilities (panel, routing, assistants by job), prod status from code.
T='#/brain/st-tech/'; G=T+'glossary#'; L2=T+'l2-ai'
FE='ti-assist-fe@bb6b551 packages/ti-assist/src/'; AIS='assist-interaction-service@c4af073 src/'; R='assistants-registry@42f827a assistants/'
ATLAS=[
 ('The panel',[
  ('live','Chat','Ask in plain words; watch the steps; answer streams in','streamed text · thinking steps',G+'ais',FE+'stores/message.store.ts; components/messages/thought-process-message.tsx'),
  ('live','Suggestions','A new chat offers starters like “How to book a new job?”','3 starters from the assistant',G+'ais',FE+'modules/interaction/components/interaction-new-session.tsx; '+AIS+'SuggestionService'),
  ('live','Cards · panels · MCP apps','A recommendation card you confirm; a report opens beside the chat','cards · artifacts · gen UI',G+'ais',FE+'components/messages/message.tsx; artifact-panel/panel-body.tsx (McpAppLoader); generative-ui/'),
  ('live','Acts in the page','The assistant opens a screen in the web app for you','host tools in the browser',G+'ais',FE+'stores/tool-executor.store.ts; assist-utils tool-registry'),
  ('live','History · feedback','Thumbs-down a wrong answer with a reason; reopen old chats','stored in AIS',G+'ais',FE+'stores/feedback.store.ts; modules/interactions-history'),
  ('live','Dictation','Speak the question instead of typing it','browser speech-to-text',G+'ais',FE+'stores/dictation.store.ts'),
 ]),
 ('AIS routing',[
  ('live','Access rules','A user without the capacity permission never reaches Capacity rules','flag · gate · permission',L2,AIS+'App/Services/Pipeline/AccessRuleFilterStage; App/Models/AccessRules.cs (LaunchDarkly, MetaDb, AccountService)'),
  ('live','Picks the assistant','“Show me warranty jobs” lands on Global search','pin · LLM pick · page match',L2,AIS+'App/Services/Pipeline (explicitAssistantSelector, semanticSelector = Azure OpenAI, UrlSelectorStage)'),
  ('live','Stores the chat','Every message kept; analysts read it in Snowflake','Postgres → Snowflake',L2,AIS+'MessageService.cs (messages, interactions); k8s-prod-v2@63fd004 debezium-connector-atlas-pgdb.yaml'),
  ('live','Guidance cards','The workspace suggests a next step; Do or Undo','workspace widget',L2,'ti-assist-fe@bb6b551 packages/workspace-recommendations; '+AIS+'GuidanceDbContext'),
 ]),
 ('Help and search',[
  ('live','How-to support bot','“How to book a new job?”','default for everyone',L2,R+'ose_support_bot.yaml'),
  ('cohort','Global search','“Show me warranty jobs”','flag · ML platform',L2,R+'global_search_assistant.yaml (prod.ml.st.dev, permission)'),
  ('setting','Spotter charts','“How many jobs did we finish each month?” → a chart','gate + flag · runs in AIS',L2,R+'embedded-analytics.yaml (local in AIS, gate Reporting:EnableReportingEmbeddedBi, flag spotter-in-atlas)'),
  ('live','Mute notifications','“Stop sending me Atlas notifications”','runs inside AIS',L2,R+'notification_config_agent.yaml (local)'),
 ]),
 ('Business areas',[
  ('live','Capacity rules','“Increase capacity threshold for demand jobs.”','permission · ML platform',L2,R+'capacity_rule_builder_assistant.yaml (ML platform)'),
  ('live','Contact center','Call volume and agent performance across companies','CCPro · EH only',L2,R+'ccpro_manager_assistant.yaml (ML platform)'),
  ('setting','Commercial prospecting','“Find facility managers at commercial properties nearby”','tenant gate · ML platform',L2,R+'commercial_prospecting_assistant.yaml (ML platform)'),
  ('cohort','Fleet','“Average cost of oil changes across my fleet”','flag · fleet service',L2,R+'fleet_pro_assistant.yaml (fleet service)'),
  ('setting','Marketing','“Which Marketing Pro campaigns should I run?”','tenant gates · flag',L2,R+'marketing_ads_assistant.yaml (gate), marketing_autopilot_assistant.yaml (signalr, flag)'),
  ('setting','Sales performance','Close rates and deal sizes, coaching per salesperson','tenant gates · Azure Function',L2,R+'salespro_assistant.yaml'),
 ]),
 ('Owner and agentos',[
  ('cohort','TitanBot · owner CoS','Owner: “How is my business doing this month?”','flag; replaces all others',G+'titanbot',R+'titanbot.yaml (flag titanbot-owner-assistant; every other assistant requires it false)'),
  ('cohort','agentos for everything','“What’s my revenue by business unit?”','demo flag · all to agentos',G+'agent-runtime',R+'agentos_connection.yaml (agent-os-in-atlas-demo; other assistants route only when it is false)'),
  ('cohort','16 role assistants','Dispatcher: “Who can take an emergency call this afternoon?”','one flag per role',G+'agent-runtime',R+'agentos_<role>.yaml (flag agent-os-demo-<role>)'),
  ('cohort','Named agents','A chat opened with one specific agent, pinned','flag atlas-bot-only',G+'agent-runtime',R+'agentos_agent.yaml (flag atlas-bot-only)'),
 ]),
 ('Off in prod',[
  ('off','HVAC field assist ×5','Tech: superheat calc, find a control board SKU','Azure Function · prod off',L2,R+'field_assist_*.yaml (prod enabled false)'),
  ('off','Job · daily log · forms','“Does this customer have any outstanding balances?”','in-app helpers · prod off',L2,R+'job_assistant.yaml, dailylog_assistant.yaml, forms_assist.yaml'),
  ('off','Financing optimizer','“Suggest financing settings that would lift revenue”','dev URL only',L2,R+'financing_sales_optimization_assistant.yaml'),
  ('off','Gen UI demos','“Show me contacts” as UI components','test bots',L2,R+'gen_ui_crew_bot.yaml, gen_ui_mock_bot.yaml'),
 ]),
]
