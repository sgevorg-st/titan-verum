# How does ST R&D run Q4+, and why is AgentOS shaped this way?

Level 0 · Down: [structure](#/brain/st-rnd/structure) · [rhythm](#/brain/st-rnd/rhythm) · [calendar](#/brain/st-rnd/calendar) · [why AgentOS](#/brain/st-rnd/agentos-why) · Last checked: 2026-12-23 · Refreshed weekly (Tue) by `jobs/tech-map/rnd/run.sh` · Tags: `read` = stated in a source below · `inferred` = our conclusion · Newest source wins

## The story in one screen

- **What R&D runs:** 9 priorities (6 Big Bets, 3 Core Platform). Each breaks into FY27 Jira Initiatives, one Epic per squad, and Stories. `read`
- **How it's steered:** every Monday, two exec reviews (Red Risks, then Show & Tell) run off a tracker that reads Jira and colors every Initiative. `read`
- **The goal date:** every P0 in GA with real customers before the PE Symposium (Mar 24–25). GA ships by 86 Dublin (feature complete Feb 12). `read`
- **Where AgentOS fits:** AgentOS & Analytics is one of the 3 Core Platform priorities, with 10% of R&D. Its shape comes from Ankur's FY28 bet: one number (TitanLens), one brain per customer business, agents bound by people's rules. `read`
- **The open question:** does the brain beat agents that read ServiceTitan directly? Gate A was set as the stop test. No result has been posted. `read`

<div class="diagram"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 500" font-family="-apple-system, Helvetica, Arial, sans-serif" font-size="13"><defs><marker id="r0" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#555"/></marker></defs><style>.proc{fill:#fff;stroke:#444;stroke-width:1.3}.ai{fill:#e6f0ff;stroke:#2f5fb3;stroke-width:1.7}.user{fill:#fff4e0;stroke:#b07a1e;stroke-width:1.3}.band{fill:#fbfbfb;stroke:#999;stroke-dasharray:4 3}.t{fill:#111}.s{fill:#666;font-size:11}.h{font-weight:700;font-size:13;fill:#444}.ln{stroke:#555;stroke-width:1.3;fill:none;marker-end:url(#r0)}.lab{fill:#8a5a10;font-size:11}</style>
<text class="h" x="20" y="18">Who steers</text><text class="h" x="320" y="18">Structure (Jira)</text><text class="h" x="660" y="18">Machinery</text>
<a href="https://docs.google.com/document/d/1KIfEsLoCKxQuqj6GPfln59i0ye_3fxrpg2Woe5ZPxNk/edit" target="_blank"><title>read · FY28 vision (Ankur, Nov 11); Playbook Overview: Core Platform, 10% of R&amp;D; bigbet_roster</title><rect class="ai" x="20" y="30" width="250" height="56" rx="8"/><text class="t" x="145" y="53" text-anchor="middle" font-weight="600">AgentOS &amp; Analytics</text><text class="s" x="145" y="70" text-anchor="middle">Core Platform · 10% of R&amp;D · Ankur, Parag</text></a>
<a href="https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN" target="_blank"><title>read · Playbook Commit tab: Abhi sets P0/P1; dashboard exec_feedback: execs Abhi, Vahe, Chris Petros, Alex Kablanian, Tom Howard, Ara Mahdessian</title><rect class="user" x="20" y="120" width="250" height="56" rx="8"/><text class="t" x="145" y="143" text-anchor="middle" font-weight="600">Execs · Abhi (CTPO) chairs</text><text class="s" x="145" y="160" text-anchor="middle">set P0/P1 · give exec feedback</text></a>
<a href="https://servicetitan.slack.com/archives/C0C6G940DPE/p1793682649039529" target="_blank"><title>read · Michele's Nov 3 post runs the Jira load and names Monica for Initiative Tasks; Mercedes answers in its thread · titles from Slack profiles</title><rect class="user" x="20" y="210" width="250" height="80" rx="8"/><text class="t" x="145" y="231" text-anchor="middle" font-weight="600">R&amp;D program team</text><text class="s" x="145" y="248" text-anchor="middle">Michele Lundahl · Chief of Staff, R&amp;D</text><text class="s" x="145" y="263" text-anchor="middle">Monica Brazelton · Jira &amp; R&amp;D tools</text><text class="s" x="145" y="278" text-anchor="middle">Mercedes Harris · program mgr (AgentOS)</text></a>
<a href="https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN" target="_blank"><title>read · Playbook Overview: Big Bets = Enterprise, Simplicity &amp; Onboarding, Max, Trades, Homh, Unified Platform; Core Platform = AgentOS &amp; Analytics, Software Factory, Reliability</title><rect class="proc" x="320" y="30" width="260" height="56" rx="8"/><text class="t" x="450" y="53" text-anchor="middle" font-weight="600">Priority (9)</text><text class="s" x="450" y="70" text-anchor="middle">6 Big Bets + 3 Core Platform</text></a>
<a href="https://servicetitan.atlassian.net/issues/?jql=project%20%3D%20FY27%20AND%20issuetype%20%3D%20Initiative%20ORDER%20BY%20key" target="_blank"><title>read · all Initiatives in the FY27 Initiatives Jira project · Playbook Jira tab: 1 Initiative = 1 quarter, PP into GA; Monica Nov 21: a shippable business outcome in two phases</title><rect class="proc" x="320" y="120" width="260" height="56" rx="8"/><text class="t" x="450" y="143" text-anchor="middle" font-weight="600">Initiative · FY27-xxx</text><text class="s" x="450" y="160" text-anchor="middle">1 quarter · PP then GA · P0 or P1</text></a>
<a href="https://servicetitan.slack.com/archives/C0C6G940DPE/p1793682649039529" target="_blank"><title>read · Playbook Jira tab: 1 Epic = 1 release, Fix Version set; Michele Nov 3: one Epic per impacted squad</title><rect class="proc" x="320" y="210" width="260" height="56" rx="8"/><text class="t" x="450" y="233" text-anchor="middle" font-weight="600">Epic · one per squad</text><text class="s" x="450" y="250" text-anchor="middle">1 Epic = 1 release (Fix Version)</text></a>
<a href="https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN" target="_blank"><title>read · Playbook Jira + Agentic Ops tabs: GitHub activity moves Stories; status rolls up</title><rect class="proc" x="320" y="300" width="260" height="50" rx="8"/><text class="t" x="450" y="320" text-anchor="middle" font-weight="600">Stories · Dev Tasks · Bugs</text><text class="s" x="450" y="336" text-anchor="middle">moved by GitHub activity</text></a>
<a href="https://servicetitan.slack.com/archives/C0CLLMK9MH6" target="_blank"><title>read · opens #rnd_q4_all_big_bets, the central Q4+ channel · Playbook Overview + bigbet_roster: one public channel per bet; Michele Oct 22: "Our agents read this channel too"</title><rect class="proc" x="660" y="30" width="320" height="56" rx="8"/><text class="t" x="820" y="53" text-anchor="middle" font-weight="600">#rnd_q4_&lt;bet&gt; channels</text><text class="s" x="820" y="70" text-anchor="middle">one per bet · the tracker's agents read them</text></a>
<a href="https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ" target="_blank"><title>read · Michele Nov 3: "our source for all reviews"; Monica Dec 3: Coaching Agent; dashboard: Jira via hourly sheets</title><rect class="proc" x="660" y="110" width="320" height="76" rx="8"/><text class="t" x="820" y="133" text-anchor="middle" font-weight="600">Q4+ Delivery tracker</text><text class="s" x="820" y="150" text-anchor="middle">Jira hourly · Slack · Red Risks sheet · exec feedback</text><text class="s" x="820" y="166" text-anchor="middle">Coaching Agent: Green / Yellow / Red per Initiative</text></a>
<a href="https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249" target="_blank"><title>read · Monica Dec 17: next weeklies Mon Jan 4, none Dec 21/28, asks · first checkpoint Nov 30, agenda Red Risks then Show &amp; Tell (Monica Nov 21)</title><rect class="proc" x="660" y="215" width="320" height="56" rx="8"/><text class="t" x="820" y="238" text-anchor="middle" font-weight="600">Monday checkpoint (×2)</text><text class="s" x="820" y="255" text-anchor="middle">Big Bets · Core Platform: Red Risks → Show &amp; Tell</text></a>
<a href="https://servicetitan.slack.com/archives/C0C6G940DPE/p1796322596004929" target="_blank"><title>read · Monica Dec 3 thread; dashboard exec_feedback: Claude writes items from transcripts, closes them when Jira covers them</title><rect class="proc" x="660" y="300" width="320" height="50" rx="8"/><text class="t" x="820" y="320" text-anchor="middle" font-weight="600">Exec feedback</text><text class="s" x="820" y="336" text-anchor="middle">Asks · Concerns · Decisions, logged from transcripts</text></a>
<path class="ln" d="M270,58 H318"><title>read · AgentOS &amp; Analytics is one of the 3 Core Platform priorities (Playbook Overview)</title></path>
<path class="ln" d="M270,148 H318"><title>read · Abhi sets P0 (committed) / P1 (if capacity); scope frozen at Q4 Lock Nov 9 (Playbook Commit tab)</title></path>
<path class="ln" d="M450,86 V118"><title>read · a priority breaks into Initiatives</title></path><text class="lab" x="456" y="106">breaks into</text>
<path class="ln" d="M450,176 V208"><title>read · one Epic per impacted squad, parent = Initiative</title></path>
<path class="ln" d="M450,266 V298"><title>read · Stories under each Epic</title></path>
<path class="ln" d="M660,148 H582"><title>read · tracker reads Initiatives, Epics, bugs from Jira hourly; Action tab writes PP/GA dates back</title></path><text class="lab" x="621" y="141" text-anchor="middle">reads Jira</text>
<path class="ln" d="M820,86 V108"><title>read · Readiness/Status agents read the Big Bet Slack channels (Playbook Agentic Ops)</title></path>
<path class="ln" d="M820,215 V188"><title>read · the tracker is on screen at every checkpoint (Monica Nov 21)</title></path><text class="lab" x="826" y="206">on screen</text>
<path class="ln" d="M820,271 V298"><title>read · Claude logs exec items from the meeting transcript (dashboard exec_feedback)</title></path>
<path class="ln" d="M580,238 H620 V378"><title>read · each Epic carries the release it ships in (Fix Version)</title></path><text class="lab" x="626" y="372">ships in</text>
<rect class="band" x="20" y="380" width="960" height="92" rx="8"/><text class="h" x="32" y="398">Release calendar (Q4+) · agreed Dec 9–10</text>
<a href="https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709" target="_blank"><title>read · Monica Dec 10 timeline; dashboard milestones</title><rect class="proc" x="32" y="408" width="220" height="52" rx="8"/><text class="t" x="142" y="429" text-anchor="middle" font-weight="600">85 Cairo</text><text class="s" x="142" y="446" text-anchor="middle">feature complete Jan 15 · PP</text></a>
<a href="https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709" target="_blank"><title>read · Monica Dec 10 timeline; dashboard milestones: Cohort 0 Feb 23, UAT Feb 24–26</title><rect class="proc" x="272" y="408" width="220" height="52" rx="8"/><text class="t" x="382" y="429" text-anchor="middle" font-weight="600">86 Dublin</text><text class="s" x="382" y="446" text-anchor="middle">feature complete Feb 12 · GA</text></a>
<a href="https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709" target="_blank"><title>read · Monica Dec 10 timeline: backstop only; all customers Mar 21</title><rect class="proc" x="512" y="408" width="220" height="52" rx="8"/><text class="t" x="622" y="429" text-anchor="middle" font-weight="600">87 Edinburgh</text><text class="s" x="622" y="446" text-anchor="middle">feature complete Mar 5 · fixes only</text></a>
<a href="https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709" target="_blank"><title>read · dashboard milestones Dec 10: every P0 Initiative in GA with real customers</title><rect class="user" x="752" y="408" width="216" height="52" rx="8"/><text class="t" x="860" y="429" text-anchor="middle" font-weight="600">PE Symposium</text><text class="s" x="860" y="446" text-anchor="middle">Mar 24–25 NYC · every P0 in GA</text></a>
<path class="ln" d="M252,434 H270"/><path class="ln" d="M492,434 H510"/><path class="ln" d="M732,434 H750"/>
<text class="s" x="20" y="492">Blue = AgentOS · Orange = people and the goal date · Click a box to open its source · Hover a box or arrow for the source</text></svg></div>

*Arrows: a priority breaks into Initiatives, Epics and Stories; the machinery points at what it reads.*

## Structure

**In short:** R&D works on 9 priorities. Each priority has Initiatives in the FY27 Jira space; an Initiative is one quarter's shippable outcome, shipped as Private Preview, then GA. Every squad that touches an Initiative gets one Epic under it, and the Stories under that Epic move with GitHub activity. More: [structure](#/brain/st-rnd/structure).

<details><summary>Why / how</summary>

- Big Bets: Enterprise, Simplicity & Onboarding, Max, Trades, Homh, Unified Platform. Core Platform: AgentOS & Analytics, Software Factory, Reliability. `read` (Playbook Overview)
- 1 Initiative = 1 quarter, PP into GA. 1 Epic = 1 release (Fix Version). Status rolls up from Stories to Epic to Initiative. `read` (Playbook Jira tab)
- Below Epic the guidance says Stories (plus Initiative Tasks for Design, KPIs, PP, GA), not tickets. `read`
- The Playbook files AgentOS & Analytics under Core Platform. The tracker and the exec feedback still call it a Big Bet. `read`

</details>

## Weekly rhythm

**In short:** Every Monday, execs hold two reviews, one for the Big Bets and one for Core Platform. Each review covers Red Risks first, then Show & Tell demos, with the Q4+ Delivery tracker on screen. Agents do the bookkeeping: the tracker reads Jira, its Coaching Agent colors each Initiative, and Claude logs exec asks from the meeting transcripts. More: [rhythm](#/brain/st-rnd/rhythm).

<details><summary>Why / how</summary>

- First checkpoint Nov 30. None Dec 21 or 28. The next is Jan 4: Big Bets at 10am PT, Core Platform at 11am PT. `read` (Monica, Nov 21 and Dec 17)
- Michele Lundahl (Chief of Staff, R&D) owns the process and the Show & Tell schedule. Monica Brazelton (Jira & R&D tools) runs agendas, recaps and the tracker data. Mercedes Harris is the program manager in the AgentOS channel. Abhi (CTPO) chairs. `read`

</details>

## Calendar

**In short:** Q4+ runs from the Nov 9 scope lock to the PE Symposium on Mar 24–25. Private Preview ships in release 85 Cairo and GA by 86 Dublin. 87 Edinburgh takes critical fixes only. More: [calendar](#/brain/st-rnd/calendar).

<details><summary>Why / how</summary>

- 85 Cairo feature complete Jan 15. 86 Dublin feature complete Feb 12, Cohort 0 Feb 23. 87 Edinburgh feature complete Mar 5, all customers Mar 21. `read` (Monica, Dec 10; dashboard milestones)
- This Dec 10 plan replaces the Playbook's "86 Dublin is the last Q4+ release, early March". `read`

</details>

## Why AgentOS looks like this

**In short:** Ankur's FY28 vision wants an AI chief of staff for every role, resting on three things. TitanLens is the one place numbers are defined. Each customer business has its own brain. An agent never acts beyond the rights of the person it works for. The ideas came from Murat's context-engine work and the October architecture summit. Execs then narrowed them: one Brain agent on TitanLens, Max managers first, in February. More: [why AgentOS](#/brain/st-rnd/agentos-why).

<details><summary>Why / how</summary>

- TitanLens replaces ThoughtSpot before its contract ends Mar 31, 2027. `read` (FY28 vision)
- Gate A: the brain must beat direct reads of ServiceTitan on real invoices, or "we stop". `read` (FY28 vision; Tenant Context Graph)
- The newest design is Murat's Titan Brain blueprint v1.3 (Nov 17): the context engine becomes the brain, and the brain never owns a number. `read`
- In Jira the brain sits in FY27-949, renamed "Atlas – Path to GA" on Dec 9. `read` (Mercedes, Dec 9)

</details>

## Sources

Two groups, matching the page. In each: live sources first, then newest first (newest wins). **Backs** = the sub-page whose facts it supports. Kept by the weekly job: a source that went away is struck through and marked gone.

<!-- rnd:auto:sources -->
### How R&D runs

| Date | Source | Owner | Holds | Backs |
|---|---|---|---|---|
| live (data Dec 21) | [Q4+ Delivery tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ) | data kept for Monica Brazelton | Initiative status, Coaching Agent, exec feedback (FY27-949: 14 open), milestones, roster | [rhythm](#/brain/st-rnd/rhythm) · [calendar](#/brain/st-rnd/calendar) · [structure](#/brain/st-rnd/structure) · [why AgentOS](#/brain/st-rnd/agentos-why) |
| live (last ~Dec 1) | [R&D Planning Playbook](https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN) | not shown on the page | planning layers, 9 priorities, Jira rules, timeline, PP/GA gates, Agentic Ops | [structure](#/brain/st-rnd/structure) · [rhythm](#/brain/st-rnd/rhythm) · [calendar](#/brain/st-rnd/calendar) |
| live (since Nov 21) | [#rnd_q4_all_big_bets](https://servicetitan.slack.com/archives/C0CLLMK9MH6) | Monica Brazelton | central Q4+ channel: checkpoint agendas and recaps | [rhythm](#/brain/st-rnd/rhythm) |
| live (since Oct 2) | [#rnd_q4_agent_os_company_brain](https://servicetitan.slack.com/archives/C0C6G940DPE) | Mercedes Harris (program mgr) | the bet, Initiatives, office hours, debates | [structure](#/brain/st-rnd/structure) · [why AgentOS](#/brain/st-rnd/agentos-why) |
| Dec 17 | [Monica: Jan 4 weeklies](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249) | Monica Brazelton | next weeklies Jan 4 (Big Bets 10am, Core Platform 11am PT), asks, Show & Tell list | [rhythm](#/brain/st-rnd/rhythm) · [structure](#/brain/st-rnd/structure) |
| Dec 10 | [Monica: Q4+ release timeline](https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709) | Monica Brazelton | 85 / 86 / 87 dates, PE Symposium goal | [calendar](#/brain/st-rnd/calendar) |
| Dec 9 | [Mercedes: current Initiatives](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796769840679649) | Mercedes Harris | FY27-949 renamed, 950/952 out, 1511 in | [structure](#/brain/st-rnd/structure) · [why AgentOS](#/brain/st-rnd/agentos-why) |
| Dec 9 | [Monica: PP/GA ask, #rnd_org](https://servicetitan.slack.com/archives/C034QJWR2DP/p1796768213044889) | Monica Brazelton | PP/GA rules, Action tab writes to Jira | [structure](#/brain/st-rnd/structure) · [calendar](#/brain/st-rnd/calendar) |
| Dec 3 | [Monica: Coaching Agent + exec feedback](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796322596004929) | Monica Brazelton | scoring signals, open exec feedback list | [rhythm](#/brain/st-rnd/rhythm) · [why AgentOS](#/brain/st-rnd/agentos-why) |
| Nov 21 | [Monica: weekly checkpoint](https://servicetitan.slack.com/archives/C0C6G940DPE/p1795217398906739) | Monica Brazelton | Monday agenda, what an Initiative is | [rhythm](#/brain/st-rnd/rhythm) · [structure](#/brain/st-rnd/structure) |
| Nov 21 | [Monica: tracker tabs](https://servicetitan.slack.com/archives/C0C6G940DPE/p1795218481638589) | Monica Brazelton | the tracker's tabs, on screen at every checkpoint | [rhythm](#/brain/st-rnd/rhythm) |
| Nov 10 | [Parag: FY27-950 to exploration](https://servicetitan.slack.com/archives/C0C6G940DPE/p1794270788224149) | Parag Kulkarni | FY27-950 moved from P1 to Under Exploration | [structure](#/brain/st-rnd/structure) |
| Nov 6 | [Mercedes: domain-team Epics](https://servicetitan.slack.com/archives/C0C6G940DPE/p1793987728080219) | Mercedes Harris | domain work as child Epics with depends-on links | [structure](#/brain/st-rnd/structure) |
| Nov 3 | [Michele: Initiatives in Jira](https://servicetitan.slack.com/archives/C0C6G940DPE/p1793682649039529) | Michele Lundahl | FY27-949…953, Epics per squad, tracker = source for reviews | [structure](#/brain/st-rnd/structure) · [rhythm](#/brain/st-rnd/rhythm) |

### Why AgentOS

| Date | Source | Owner | Holds | Backs |
|---|---|---|---|---|
| Dec 2 | [Ankur: TitanLens is now ours](https://servicetitan.slack.com/archives/C0C8DJVBXME/p1796167406517079) | Ankur Bhatt | AgentOS team takes agent loop + knowledge; Data team takes BI | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Nov 17 | [Titan Brain blueprint v1.3](https://claude.ai/artifact/MMdD56zJ2C8WcTbNrPWSkF?sk=rZitHSRxy7k6Bdz66GYK9A) | Murat Ezbiderli | newest design: context engine = brain, proactive, never owns a number, V0/V1/V2 | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Nov (edited ~Dec 18) | [Titan Brain deck](https://claude.ai/artifact/JeHM59VPrTia51BSV8Bbap?sk=TVXRfHu1Mrab28hgCJcNug) | "The Brain Team" | blueprint in short; staging slide older than v1.3 | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Nov 11 | [FY28 vision: AgentOS and Analytics](https://docs.google.com/document/d/1KIfEsLoCKxQuqj6GPfln59i0ye_3fxrpg2Woe5ZPxNk/edit) | Ankur Bhatt | one number, one brain, agents under people's rules, Gate A, FY27-949/951/953 (created Oct 23) | [why AgentOS](#/brain/st-rnd/agentos-why) · [calendar](#/brain/st-rnd/calendar) |
| Nov 11 | [Platform vs Atlas thread](https://servicetitan.slack.com/archives/C0C6G940DPE/p1794421737399199) | Vahe Kuzoyan, Murat Ezbiderli | "reads heavily as a thing for Atlas" vs "not Atlas specific" | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Nov 11 | [Scoped Company Brain (appraisal engine)](https://claude.ai/artifact/ELdVGo9cTrqGcUBiF5pN65?sk=NgsMW3w6ReM5bH10c0HlTg) | no byline | brain = goals + appraisal + reaction loop; scopes from individual to platform | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 23 | [Ankur: the bet in one post](https://servicetitan.slack.com/archives/C0C6G940DPE/p1792785811911309) | Ankur Bhatt | three legs + Gate A | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 14 | [Summit Track 1: TitanLens review + governance readout](https://claude.ai/artifact/6DNTFizmRmiUEzjVUDika5?sk=2fmmGpIm7Kq92IYJQ3xBUQ) | Thread 1 + Murat, Brian Seekford | TitanLens as one semantic layer; GUM roles, policy before the model | [why AgentOS](#/brain/st-rnd/agentos-why) · [calendar](#/brain/st-rnd/calendar) |
| Oct 14 | [Summit Track 3: Company Brain review](https://claude.ai/artifact/VUGJ7mGgPhFkNCsPipBQwk?sk=18J0D0Q552-5NfDOoXN5BQ) | Arman | one brain per tenant, 3 layers, fund Phase 0 + Gate A | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 13 (edited ~Dec 19) | [Summit Track 2: skills, automation, governance](https://claude.ai/artifact/FZnEmJzbC44ZtiYiLVkM9K?sk=W0UXR8hYS1JbzaxUEsBgzw) | Brian Seekford | one front door; one policy decision point; 4 asks for leadership | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 13 | [Arch summit agenda](https://docs.google.com/document/d/1lRl2JmwZ9YntvxhtIxU0b1-uPM0SJ8XIo9tQpTOI_50/edit) | Michele Lundahl | Oct 13–14 summit, 5 topics and captains | [why AgentOS](#/brain/st-rnd/agentos-why) · [calendar](#/brain/st-rnd/calendar) |
| Oct 13 | [AgentOS and Automation Hub brief](https://docs.google.com/document/d/1M07-Mr_iqz4vUczDZoJ25xiXpomr_M9tQ4Z1fF54r4o/edit) | Ankur Bhatt | AgentOS today (no registry, sync only, policy allows all); Automation Hub = triggers | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 13 | [Max Account Agent](https://docs.google.com/document/d/1gjZbD0Mt4wBFCLwCSsgOwaNyJ6npOiYm5llEWTS1Yi8/edit) | Ankur Bhatt | one agent per Max account, composed by AgentOS, not a new runtime | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 12 | [Tenant Context Graph](https://claude.ai/artifact/DjCYWMCtsUtnshnk3kJrue?sk=1ymVhvc5RQxOThjsuAQSRQ) | Ankur Bhatt | brain per tenant, work = state transitions, Gate A, Postgres on TitanRecall | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Oct 10 | [AI Crew design (Crew of Agents)](https://claude.ai/artifact/Eim64ZSxBbnAKvNjurt5XT?sk=quRNodsNmXnSchzjZJEHdQ) | Ankur Bhatt | Specialist vs Operator agents, trust per responsibility, 4 checks before acting | [why AgentOS](#/brain/st-rnd/agentos-why) |
| Jul 13 | [Atlas Evolution for TitanBot (context engine)](https://docs.google.com/document/d/1uNSfR0r8VwInFR0GzqxSeaDzjIfVTWir17rEiKHs4r8/edit) | Murat Ezbiderli | Universal Context Engine, layered context, hard-beats-soft permissions | [why AgentOS](#/brain/st-rnd/agentos-why) |
| — | [Arch summit minutes](https://docs.google.com/document/d/1QzctkA6sgQjddG58eObF4PkA7sWjyuFZL1wIpWoaUfU/edit) · not readable with our access (checked 2026-12-23) | — | the summit's decisions | — |
<!-- /rnd:auto:sources -->
