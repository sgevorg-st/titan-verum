# F1 data: Max. The agents Ara Mahdessian names in the Loom "Max Success Depends on 18 Agents"
# (jobs/product-map/sources/ara-max-success-loom.md), under the metric each one moves.
# Status comes from code only: Max Automation Catalog prod seeds, agentos-plugins packages, growth-ai.
#   python3 jobs/product-map/f1_max.py   → SVG for brain/st-product/f1-max.md
from f1 import draw, T
S='max-workspace@5e563ea src/Services/AutomationCatalog/Max.AutomationCatalog.Infrastructure/Data/Seeding/Automations/prod/'
AOP='agentos-plugins@de72620 plugins/'
KPI='titan-lens@ae59384 content-bundles/st-agent-performance-kpis.json'
L2=T+'l2-ai'; AO=T+'l3-agentos'; TLP=T+'l3-titanlens'
# column: (metric, [ (status, Ara's driver, what it does, scorecard or not, href, source) ])
MAX=[
 ('Leads',[
  ('setting','Paid ads · Google, Meta','Moves Google Ads spend toward the jobs most likely to pay well','automation, no scorecard · Meta not found',L2,S+'marketing-ads/ads-optimizer-google-v1.0.0.json:26-29 (no agent class)'),
  ('setting','Speed to lead · Yelp, Thumbtack, Angi','Follows up with inbound leads within minutes','scorecard · gate GrowthAI',L2,S+'growth/speed-to-lead-v1.1.0.json:18,26-28'),
  ('setting','Social presence','Suggests job photos to post on Facebook, Instagram, Google','automation, no scorecard',L2,S+'marketing-reputation/social-publishing-v1.0.0.json:22-25 (no agent class)'),
  ('setting','Reviews · reputation','Asks for a review after each job; answers Google reviews','2 scorecards · gate Reputation',L2,S+'marketing-reputation/review-generation-v1.0.0.json:17,26-28; review-auto-responder-v1.0.0.json:17,26-28'),
  ('setting','Email marketing','9 Marketing Autopilot campaigns: welcome, win-back, renewals and more','automations, no scorecard',L2,S+'marketing-autopilot/*.json (9 files, no agent class)'),
  ('setting','Memberships (demo card only)','Renewal and expired-membership texts to members','automations, no scorecard',L2,S+'marketing-autopilot/expiring-subscription-v1.0.0.json, expired-subscription-v1.0.0.json'),
 ]),
 ('Booking rate',[
  ('deployed','CSRs answering calls','Weekly: which CSRs to coach, which to recognize','AgentOS skill · no catalog entry',AO,AOP+'csr-weekly-attention/.claude-plugin/agentos-package.json:3,6 (voice-intelligence, ready-for-platform-intake)'),
  ('setting','Voice agent · after-hours, overflow','Answers inbound calls and books appointments','scorecard · gate VA4All or CCP voice',L2,S+'va-hamster/ai-virtual-agent-voice-v1.0.0.json:12,16-18'),
  ('deployed','Text agent','Growth AI agent type Sms; runs in prod','growth-ai · no catalog entry',L2,'growth-ai@77b0f79 src/Shared/GrowthAI.Common/Constants/AgentType.cs:9-13; k8s-prod-v2@9c02e20 prod-wus2/apps/growth-ai'),
  ('setting','Website booking · Scheduling Pro','Books appointments through the Scheduling Pro scheduler','scorecard · gate SchedulingPro',L2,S+'scheduling-pro/scheduler-booking-v1.0.0.json:18-23'),
  ('setting','Booking with Google','Books customers who find you through Reserve with Google','scorecard · gate SchedulingPro',L2,S+'scheduling-pro/reserve-with-google-booking-v1.0.0.json:18-23'),
  ('deployed','Capacity','Ask Atlas: over or under capacity, which days are tight','AgentOS skill · no catalog entry',AO,AOP+'marketer-campaign-launch/.claude/skills/mdo-demand-capacity (Marketing, ready-for-platform-intake)'),
  ('off','Confirmations · cancellations','Demo card: texts confirmations and reminders','not in catalog · AgentOS skill QA only',AO,AOP+'booking-rep-appointment-confirmation/.claude-plugin/agentos-package.json:3,6 (Penguin (CCP), testing)'),
  ('setting','Unbooked call recovery (demo card only)','Texts callers whose call was missed, and scheduler drop-offs','automations, no scorecard',L2,S+'marketing-autopilot/missed-call-sms-v1.0.0.json:18-22; scheduling-pro/abandoned-lead-sms-recovery-v1.0.0.json:22-24'),
 ]),
 ('Average ticket',[
  ('setting','Right tech on each job','Assigns the best technicians to the best opportunities','scorecard · gate SmartDispatch',L2,S+'dispatch-pro/ai-technician-auto-assignment-v1.0.0.json:13,18-19'),
  ('off','Present estimates · options','No agent in code; option-rate KPIs exist, disabled','not found as an agent',TLP,'searched catalog seeds, growth-ai, agentos-plugins; '+KPI+':497,1005-1053'),
  ('off','Lead with financing','No agent in code; a financing-offered KPI exists, disabled','not found as an agent',TLP,'searched catalog seeds, growth-ai, agentos-plugins; '+KPI+':522'),
  ('setting','Follow up on unsold estimates','Follow-up texts; ranks open follow-ups by chance to close','automations, no scorecard',L2,S+'marketing-autopilot/unsold-estimate-v1.0.0.json:20-23; field-pro/ai-suggested-follow-ups-v1.0.0.json:14-15'),
  ('setting','Coach technicians','Records visits into transcripts, scorecards, coaching moments','automations, no scorecard',L2,S+'field-pro/automated-field-recordings-v1.1.0.json:15-16; day-in-review, pre-job-briefs, daily-manager-insights-email'),
  ('setting','Appointment Move Up (not in the Loom)','Moves an appointment up when an earlier slot opens','scorecard · gate GrowthAI',L2,S+'growth/move-up-assist-v1.0.0.json:19,28-30'),
 ]),
]
LEGEND='* Agent list in progress, may change · Green dashed = in the Max catalog in prod, on per tenant by gate · Grey dotted = runs in prod, not in the catalog · White = not found as an agent, or QA only · scorecard = card on Agent Performance · Click: tech · Hover: source'
if __name__=='__main__': print(draw(MAX, LEGEND))
