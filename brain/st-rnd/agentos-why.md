# Why is AgentOS shaped the way it is?

Level 1 · Up: [R&D index](#/brain/st-rnd/index) · Last checked: 2026-12-23 · Refreshed weekly (Tue) · Tags: `read` / `inferred` · Newest source wins

## The story in one screen

- **The bet:** an AI chief of staff for every role, resting on one number (TitanLens), one brain per customer business, and agents that never exceed the rights of the person they work for. `read` (Ankur, FY28 vision)
- **Where it came from:** Murat's context-engine design (Mar–Jul), then the October architecture summit. The summit had one track with three threads: TitanLens, governance, Company Brain. `read`
- **What execs narrowed it to:** one Brain agent on TitanLens, for Max managers first, in February. Customers come first; internal reuse is a bonus. `read` (Nov 5, Nov 30)
- **The newest design:** Murat's Titan Brain blueprint v1.3 (Nov 17). The context engine becomes the brain, the brain speaks up first, and it never owns a number. `read`
- **The open question:** Gate A says the brain must beat direct reads of ServiceTitan, or stop. No result has been posted, and the blueprint doesn't mention it. `read`

## The FY28 bet

**In short:** Ankur's vision (Oct 23, edited Nov 11) ties AgentOS and Analytics into one bet. TitanLens becomes the one place numbers are defined, and each customer business gets its own brain. Every agent acts inside the rights of the person it works for, checked at one policy point. The bet carries no bookings number of its own; it depends on Max's $73M+ FY28 bookings.

<details><summary>Why / how</summary>

- **One number:** TitanLens is "the one place that defines and calculates each number". ThoughtSpot isn't renewed after Mar 31, 2027. Metric definitions exist in four copies today. `read` (vision §5–6)
- **One brain:** "Each customer business got its own Company Brain". It points at ServiceTitan as the system of record. Every update needs evidence, and owners can inspect and reset it, because "an early TitanBot memory got corrupted". `read`
- **People's rules:** "An agent's access never exceeds the permissions of the person it works for." There is one policy decision point at the action API (allow, deny, require approval). "Memory informs, never authorizes." `read` (vision §6–7)
- **Gate A:** the brain must "beat direct reads of ServiceTitan on last month's real invoices, on outcome, latency, or cost, within p95 300 ms". If it doesn't, "we stop". `read`
- The bet has three FY27 Initiatives (949, 951, 953), and 21 other FY27 Initiatives depend on them. The captains are Ankur Bhatt and Parag Kulkarni; Murat, Kalpana Jogi and Nick Naaman are secondary. `read`
- The moat: data only ServiceTitan holds, meaning decisions as they happen and what customers told us. `read` (vision §5, §10)

</details>

## Where it came from

**In short:** in March–July, Murat designed a Universal Context Engine ("King of the stack") with layered context, where hard permissions always beat soft rules. In September–October, Ankur's docs set three rules: AgentOS composes agents from personas and plugins rather than building new runtimes, governed policy narrows and never widens, and Automation Hub runs triggers while AgentOS supplies judgment.

<details><summary>Why / how</summary>

- **Atlas Evolution for TitanBot** (Murat, Mar 25 → Jul 13):
  - Atlas V1 was built by "a team of 2.5 people".
  - V2: "context is KING", plus a runtime that needs no code or deploys per agent.
  - Context is layered agent → tenant → user. Hard constraints (IUM scopes, AS rules) beat soft ones written in plain language.
  - `read`
- **Max Account Agent** (Ankur, Oct 13): one agent per Max account for its whole life. "Not a new runtime. AgentOS composes and governs it." Its goal is stored as governed policy: "Nothing learned can widen it." `read`
- **AgentOS and Automation Hub brief** (Ankur, Oct 13): what AgentOS is today. `read`
  - A generic runtime with no agent registry: 46 plugin packages, 114 skills, 31 personas.
  - Only a synchronous call, capped at 300 s, and a policy check that "allows everything".
  - "Most AI volume runs outside AgentOS": Atlas had 3,539 interactions in 30 days, Marketing Autopilot 185,150.
  - Hypothesis: Automation Hub does triggers and writes, AgentOS skills do judgment.
- **Newer docs replace older ones:** Murat's March design had an Agent Registry; the October docs compose agents from Personas instead. Murat used ThoughtSpot as the semantic layer; the vision retires it. `inferred`

</details>

## The October summit

**In short:** on Oct 13–14 in LA, the AgentOS / Analytics / Company Brain track split into three threads. Thread 1 proposed TitanLens as the single semantic layer for BI and agents. Thread 2 agreed on one policy decision point, roles from GUM, and an identity for each agent. Thread 3 proposed one brain per tenant and asked for funding to run Phase 0 against Gate A.

<details><summary>Why / how</summary>

- All three threads serve one question: "What is the most important thing for me to focus on today?" `read` (Track 1)
- Thread 2, led by Murat and Brian Seekford: `read` (Track 1 readout; Track 2)
  - Requests are checked before the model call. The same enforcement applies to AgentOS and Automation Hub.
  - "Policy is not AI-only."
  - Still open: who owns the policy engine (GUM or AgentOS) and identity for unattended runs.
- Thread 3, led by Arman, proposed three layers with one owner each: `read`
  - metric definitions in Git (data platform)
  - the Tenant Context Graph (AgentOS)
  - Business Memory (AgentOS, on TitanRecall)
- Ankur's pre-summit designs:
  - **Tenant Context Graph** (Oct 12): agent work is a state transition on a business object; "Memory never creates authority"; Postgres per tenant. `read`
  - **AI Crew** (Oct 10): Specialist vs Operator agents, trust set per responsibility, and four checks before any action. `read`
- The minutes doc isn't readable with our access. `read`

</details>

## What execs ruled since

**In short:** after the summit, execs narrowed the brain to one agent on TitanLens for Max managers, due in February, with customers first. They took agent identity off the Q4 critical path, made latency and reliability P0, and on Dec 7 asked for the Brain's resourcing list. All 14 items on FY27-949 are still open.

<details><summary>Why / how</summary>

- Nov 5, Decision (Abhi, Vahe): one Brain agent on TitanLens, February, sized for low thousands of Max managers. The order is Max managers, then standalone features, then everyone. `read`
- Nov 9, Decision: Q4 doesn't depend on agent identity; agents act as the signed-in user. Latency and reliability are P0: under 15 s and 99.95%, tracked as one p95 number. `read`
- Nov 12, Decision: the order of agent work is discover/enable → audit/control → richer capabilities → migrate existing agents last. `read`
- Nov 30, Ask: customers first, internal reuse "is a bonus". `read`
- Dec 2: "TitanLens is now ours." The AgentOS team takes the agent loop, knowledge and learning; the Data team takes BI. `read` (Ankur)
- Dec 7, Ask (Abhi): the final Company Brain resourcing list. `read`

<!-- rnd:auto:exec-feedback -->
**Open exec feedback on the AgentOS bet** · 24 open, 2 closed · FY27-921: 2 · FY27-949: 14 · FY27-950: 3 · FY27-953: 2 · bet-level: 3 · tracker `exec_feedback` v28 (2026-12-21) · `read` · [tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ)

| Raised | Initiative | Type | Who | Item | Why still open |
|---|---|---|---|---|---|
| 2026-12-07 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi | Once the Company Brain resourcing list is final, bring it to Abhi the same day so it gets resolved with new headcount or by moving people from other teams. | FY27-949 still lists no added Company Brain staffing or a final resourcing list. |
| 2026-12-07 | [FY27-953](https://servicetitan.atlassian.net/browse/FY27-953) | Ask | Abhi | Plan the Analytics 3.0 dashboard builder, where customers build dashboards and metrics with Atlas or by hand, as a key PE Summit demo. | FY27-953 lists customer self service dashboard creation in scope, but it still does not mention the… |
| 2026-11-30 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi | Put the Company Brain for customers first, with internal reuse as a bonus, and track its deliverable as each persona getting the right insights and Q&A on its … | FY27-949 still doesn't define the Company Brain deliverable as each persona getting the right insig… |
| 2026-11-30 | [FY27-953](https://servicetitan.atlassian.net/browse/FY27-953) | Ask | Abhi | Fit Titan Lens into existing experiences rather than shipping it as a separate product: report creation in Atlas, insights in the insights area, and dashboards… | FY27-953 describes one TitanLens layer shared by Analytics, Atlas and Command Center, but it still … |
| 2026-11-16 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Decision | Abhi | Get answers reliable for today's owners before expanding Atlas to the next 500 users: clean up the global context first (retire tables that no longer exist, sp… | FY27-949 still doesn't tie wider rollout to answer quality or say owners come before non-owners, an… |
| 2026-11-16 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi and Vahe | Make Atlas content curation a dedicated, ongoing job rather than a side task: define the role and skills it needs, and bring in good-fit Customer Success staff… | FY27-949 still doesn't name a dedicated Atlas content curation role or Customer Success staffing fo… |
| 2026-11-16 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi | Grow weekly use by bringing what the Office app does today, such as dispatch changes, into Atlas: Office app users already come back every week, and the goal i… | FY27-949 plans dynamic mobile KPIs and explores office actions on mobile, but doesn't plan to bring… |
| 2026-11-12 | [FY27-921](https://servicetitan.atlassian.net/browse/FY27-921) | Ask | Vahe | Make agent-first the default: every new capability a team ships should be something Atlas can do too, not an opt-in choice for each team. | FY27-921 still has the internal V3 set at P1, dependent on 25 other squads and needing executive di… |
| 2026-11-12 | [FY27-921](https://servicetitan.atlassian.net/browse/FY27-921) | Decision | Abhi | Make Brian Seekford the engineering champion for API v3, with a PM, covering the business operations each domain exposes, not only the technical layer. | FY27-921 lists Chris Humphreys as Eng DRI and Krishna Kapila as Prod DRI and does not name Brian Se… |
| 2026-11-12 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi and Vahe | Settle the AgentOS compute runtime (ShiftAgent, Cloudflare or self-hosted) and close the topic, judging the vendor on long-term scale, security and stability. … | FY27-949 still doesn't record a decision on the AgentOS compute runtime. |
| 2026-11-09 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Decision | Abhi | Q4 deliverables won't depend on agent identity; agents act on behalf of the signed-in user for now. Dmitry Pugachev and Girish Chander own the agent identity p… | FY27-949 keeps separate agent identity out of scope, but the agent identity plan of record still is… |
| 2026-11-09 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Concern | Abhi | Agent latency and reliability are top priority (P0) because they block expanding field and office AI, such as the AR clerk agent. Ankur Bhatt owns the fix; tra… | FY27-949 sets latency under 15 seconds and 99.95% availability, but there is still no week-over-wee… |
| 2026-11-09 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Vahe | Give internal teams a sandbox to try new AI-lab capabilities against production resources before they're fully built into the platform. | The FY27-949 write-up still has no sandbox for internal teams to try AI-lab capabilities against pr… |
| 2026-11-09 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Decision | Vahe and Abhi | Order the agent work: one place to find and turn on every AI capability, then one place to audit and control what agents do, then richer capabilities, and movi… | FY27-949 still doesn't set out the agent work order or a deadline for moving existing agents onto A… |
| 2026-11-09 | [FY27-950](https://servicetitan.atlassian.net/browse/FY27-950) | Decision | Vahe | Keep accounting data ingestion under exploration for Q4. If the accounting team can't build it in the standard pipeline, Zackoff can prototype the integrations… | FY27-950 now shows as Under exploration, but its write-up doesn't mention the sandbox prototype pat… |
| 2026-11-05 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Decision | Abhi and Vahe | Build the Company Brain as one Brain agent on Titan Lens and its existing components, targeting February and sized for low thousands of Max manager users. It s… | The FY27-949 write-up mentions TitanLens customers and onboarding, but still doesn't name Titan Len… |
| 2026-11-05 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Vahe and Abhi | Prove quality: gate Company Brain changes on tests with realistic data, not unit tests alone, and show in one platform view how Atlas is doing for every person… | FY27-949 lists a Quality Harness with E2E tests and evals in CI/CD, but still doesn't require reali… |
| 2026-11-05 | [FY27-950](https://servicetitan.atlassian.net/browse/FY27-950) | Ask | Vahe | Define accounting ingestion by the outcomes it enables: a full P&L summary, marketing spend and ROI, and construction month-end close and WIP, in line with the… | FY27-950 names ROAS and job profitability only; no P&L summary or month-end close outcomes. |
| 2026-11-05 | [FY27-950](https://servicetitan.atlassian.net/browse/FY27-950) | Decision | Vahe | Build accounting ingestion through the standard accounting data pipeline, with no shortcuts, so the whole accounting dataset comes in, not only reconciliation … | FY27-950 calls for reusable integration patterns but not the accounting pipeline or the whole datas… |
| 2026-11-05 | bet-level | Decision | Abhi | Add one or two engineers to the Atlas core platform work and retire or replace the existing Office app functionality. | FY27-949 lists no added staffing and does not mention retiring or replacing the existing Office app. |
| 2026-11-05 | bet-level | Ask | Abhi | Focus AgentOS on foundational platform problems first, and list its platform deliverables as Epics so dependent teams can sequence their work. | FY27-949, FY27-950 and FY27-951 name no Epics, and FY27-949 spans five pillars with 19 scope items;… |
| 2026-11-05 | bet-level | Ask | Abhi | Settle the Titan Lens support and on-call model, including AgentOS staffing for it. | No support model or staffing for Titan Lens is in the AgentOS write-ups. |
| 2026-11-03 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Vahe | Keep Titan Lens working for today's users, Aspire, ST Corporate and the internal Lens instance while it becomes the Company Brain, and show what stays the same… | The FY27-949 write-up still doesn't say how Titan Lens keeps working for today's users, Aspire, ST … |
| 2026-11-03 | [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Ask | Abhi and Vahe | Publish one aligned, phased Company Brain plan the leads all agree on, so everyone is writing code by Dec 1. It should settle the architecture, compute and ind… | The FY27-949 write-up still has no aligned, phased Company Brain plan covering architecture, comput… |
<!-- /rnd:auto:exec-feedback -->

</details>

## The newest design

**In short:** Murat's Titan Brain blueprint v1.3 (Nov 17) makes the brain an agent that reasons between conversations and speaks up first. It runs on the context engine, with a 0.5 s `/context` budget so the person never waits. It reads numbers from TitanLens and never owns one. Delivery is staged: V0, V1 at end of December, V2 at end of February.

<details><summary>Why / how</summary>

- "Titan Brain is what delivers Max." "A store waits for a question, and Max needs something that speaks up first." `read` (blueprint, D10)
- One architecture for ST Core, FieldRoutes and Aspire; scope is a node in a realm tree. `read` (D12)
- Customers define their own persona agents and goals, and the brain appraises against them. Every action traces to a human. `read` (D5, D15)
- Storage moved from Postgres per tenant on TitanRecall (TCG, Oct) to a graph inside the context engine, with Hindsight leading (Nov 17). Newest wins. `read`
- The "Scoped Company Brain" draft (Nov 11, no byline) describes the brain as an appraisal engine: goals, appraisal, affective tag, mood, reaction. `read`
- The blueprint's V0 exit gate is a demo with p95 no worse than today. It doesn't mention Gate A. `read`

</details>

## Where the brain sits in Jira

**In short:** the brain lives in FY27-949, renamed "Atlas – Path to GA" on Dec 9. In November, Vahe said the vision "reads very heavily as a thing for Atlas". Murat answered that it is "definitely not Atlas specific".

<details><summary>Why / how</summary>

- Rename: Mercedes, Dec 9. Exchange: AgentOS channel, Nov 11. `read`
- The vision lists the platform pillars (governance, runtime, brain) under "Atlas Path to GA". `read`

</details>

## Sources

Live first, then newest first. Read bottom-up, this is how the design evolved.

<!-- rnd:auto:sources -->
- **live (data Dec 21)** · [Q4+ Delivery tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ): `exec_feedback` (FY27-949 and the bet)
- **live (since Oct 2)** · [#rnd_q4_agent_os_company_brain](https://servicetitan.slack.com/archives/C0C6G940DPE)
- **Dec 9** · [Mercedes: current Initiatives](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796769840679649)
- **Dec 3** · [Monica: Coaching Agent + exec feedback](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796322596004929)
- **Dec 2** · [Ankur: TitanLens is now ours](https://servicetitan.slack.com/archives/C0C8DJVBXME/p1796167406517079)
- **Nov 17** · [Titan Brain blueprint v1.3](https://claude.ai/artifact/MMdD56zJ2C8WcTbNrPWSkF?sk=rZitHSRxy7k6Bdz66GYK9A)
- **Nov (edited ~Dec 18)** · [Titan Brain deck](https://claude.ai/artifact/JeHM59VPrTia51BSV8Bbap?sk=TVXRfHu1Mrab28hgCJcNug)
- **Nov 11** · [FY28 vision: AgentOS and Analytics](https://docs.google.com/document/d/1KIfEsLoCKxQuqj6GPfln59i0ye_3fxrpg2Woe5ZPxNk/edit)
- **Nov 11** · [Platform vs Atlas thread](https://servicetitan.slack.com/archives/C0C6G940DPE/p1794421737399199)
- **Nov 11** · [Scoped Company Brain (appraisal engine)](https://claude.ai/artifact/ELdVGo9cTrqGcUBiF5pN65?sk=NgsMW3w6ReM5bH10c0HlTg)
- **Oct 23** · [Ankur: the bet in one post](https://servicetitan.slack.com/archives/C0C6G940DPE/p1792785811911309)
- **Oct 14** · [Summit Track 1: TitanLens review + governance readout](https://claude.ai/artifact/6DNTFizmRmiUEzjVUDika5?sk=2fmmGpIm7Kq92IYJQ3xBUQ)
- **Oct 14** · [Summit Track 3: Company Brain review](https://claude.ai/artifact/VUGJ7mGgPhFkNCsPipBQwk?sk=18J0D0Q552-5NfDOoXN5BQ)
- **Oct 13 (edited ~Dec 19)** · [Summit Track 2: skills, automation, governance](https://claude.ai/artifact/FZnEmJzbC44ZtiYiLVkM9K?sk=W0UXR8hYS1JbzaxUEsBgzw)
- **Oct 13** · [Arch summit agenda](https://docs.google.com/document/d/1lRl2JmwZ9YntvxhtIxU0b1-uPM0SJ8XIo9tQpTOI_50/edit)
- **Oct 13** · [AgentOS and Automation Hub brief](https://docs.google.com/document/d/1M07-Mr_iqz4vUczDZoJ25xiXpomr_M9tQ4Z1fF54r4o/edit)
- **Oct 13** · [Max Account Agent](https://docs.google.com/document/d/1gjZbD0Mt4wBFCLwCSsgOwaNyJ6npOiYm5llEWTS1Yi8/edit)
- **Oct 12** · [Tenant Context Graph](https://claude.ai/artifact/DjCYWMCtsUtnshnk3kJrue?sk=1ymVhvc5RQxOThjsuAQSRQ)
- **Oct 10** · [AI Crew design (Crew of Agents)](https://claude.ai/artifact/Eim64ZSxBbnAKvNjurt5XT?sk=quRNodsNmXnSchzjZJEHdQ)
- **Jul 13** · [Atlas Evolution for TitanBot (context engine)](https://docs.google.com/document/d/1uNSfR0r8VwInFR0GzqxSeaDzjIfVTWir17rEiKHs4r8/edit)
<!-- /rnd:auto:sources -->
