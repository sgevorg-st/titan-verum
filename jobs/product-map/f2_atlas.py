# F2 journey data: a person asks Atlas a question (agentos back end). Traced from code.
T='#/brain/st-tech/'; G=T+'glossary#'
FE='ti-assist-fe@bb6b551 packages/ti-assist/src/'; AIS='assist-interaction-service@c4af073 src/'; AO='agentos@996d227 '
COLS=7
ASK_LANES=[('Person','web app user','user'),('Atlas panel','in the browser','box'),('AIS','Atlas API','box'),('agent-runtime','agentos API','ai'),('Cell','sandbox on ShiftAgent','ai'),('Tools and model','called from the cell','plat')]
ASK=[
 (1,0,0,'Asks','“Revenue by unit?”',G+'ais',FE+'modules/interaction'),
 (2,1,0,'Sends','POST /v1/messages',G+'ais',FE+'stores/message.store.ts handleSubmitMessage; message-creator.store.ts; axios.store.ts (via /bffproxy)'),
 (3,2,1,'Saves, queues','Postgres · turn queue',T+'l2-ai',AIS+'App/Services/MessageService.cs CreateMessageAsync; AssistantTurnQueue'),
 (4,2,2,'Picks assistant','demo flag → agentos',T+'l2-ai',AIS+'App/Services/Pipeline (AccessRuleFilterStage, semanticSelector, UrlSelectorStage); assistants-registry@42f827a'),
 (5,3,3,'Admits turn','/v1/process · roles',G+'agent-runtime',AO+'agent-runtime/src/api/routes/process.py post_process; orchestration/turn_runner.py _resolve_roles'),
 (6,4,4,'Runs the agent','Claude Agent SDK',G+'agent-cells',AO+'cell_runtime/harness/provisioning.py (skills by role from context-engine); harness/adapters/claude_agent_sdk/adapter.py (max_turns 100)'),
 (7,5,4,'Tools, model','gateway · TitanLens · ST',T+'l2-ai',AO+'tools/titanlens.py (/api/agent/answer), tools/snowflake.py (200 rows), harness/toolhub_tools.py; MODEL__NAME prod/chat-model via ai-gateway.servicetitan.com'),
 (8,3,5,'Streams back','SSE events',G+'agent-runtime',AO+'agent-runtime/src/api/sse/encoder.py; cell_runtime/contract/events.py'),
 (9,2,5,'Saves, pushes','SignalR to panel',T+'l2-ai',AIS+'SseAssistantRequestProtocol; InteractionHub (MessageReceived, assistant_finished)'),
 (10,1,6,'Renders','text · cards · panels',G+'ais',FE+'components/messages/message.tsx; artifact-panel/panel-body.tsx (MCP apps)'),
 (11,0,6,'Reads, rates','thumbs · history',G+'ais',FE+'stores/feedback.store.ts; modules/interactions-history'),
]
