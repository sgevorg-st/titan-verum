# How is Q4+ delivery reviewed each week?

Level 1 · Up: [R&D index](#/brain/st-rnd/index) · Last checked: 2026-12-22 · Refreshed weekly (Tue) · Tags: `read` / `inferred` · Newest source wins

## The story in one screen

- **The meeting:** every Monday, two exec reviews, Big Bets then Core Platform. Each covers Red Risks first, then Show & Tell demos. `read`
- **The screen:** the Q4+ Delivery tracker, which reads Jira hourly and is "our source for all reviews". `read`
- **The bookkeeping is done by agents.** The Coaching Agent colors every Initiative, and Claude logs exec asks from the meeting transcripts. People update only Red Risks and Demo Plans. `read`
- **The people:** Michele Lundahl owns the process, Monica Brazelton runs agendas, recaps and the tracker data, and Mercedes Harris is program manager in the AgentOS channel. Abhi chairs. `read`
- **Next:** no meetings Dec 21 or 28. The next is Jan 4. `read`

## The Monday checkpoint

**In short:** two meetings: Big Bets at 10am PT, then Core Platform at 11am PT (times as of Jan 4). The agenda is Red Risks, then 5–15 minute Show & Tell slots. VPs log their Red Risks and DRIs update Jira before the meeting.

<details><summary>Why / how</summary>

- The Playbook calls it the "Weekly ET Red Risk and Delivery Review". The first one was Nov 30. `read`
- Red Risks are only for items that need an exec decision. VPs add them to the RED RISKS tab of the Q4 Initiative sheet. A risk stays Red until it is solved. `read` (Monica, Nov 21; Playbook)
- Show & Tell is 15 minutes per Initiative (5 min demo, 10 min Q&A), logged with a Loom. VPs confirm the presenter on Thursday. Michele owns the schedule (Nov 30 to Mar 1). `read`
- AgentOS's first Show & Tell was planned for Feb 15–21 (Nov 21). On Dec 7 it moved into the 11am Big Bets + Trades session (FY27-953). `read`
- Asks for Jan 4: VPs add or update Red Risks by 12pm PT Wed Dec 30. Show & Tell teams for Jan 4: Agentic Ads, Simplified UX, Booking Infrastructure, Service Mesh Routing, 95% Security Risk Reduction, One Payments Platform. `read` ([Monica, Dec 17](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249))
- Meeting times moved several times (Nov 11/12, then Dec 14 at 10am only, then 10/11 from Jan 4). Newest wins. `read` (Monica, Dec 17)

</details>

## The Q4+ Delivery tracker

**In short:** a claude.ai artifact that joins Jira, Slack and the planning sheet into one view per Big Bet and squad. Its Action tab writes PP/GA dates and the Product Package back to Jira.

<details><summary>Why / how</summary>

- Tabs: Big Bets, Dev Squads, Show & Tell schedule, Red Risks, Action. `read` (Monica, Nov 21; Dec 8)
- Data: Jira through hourly Google Sheets (Initiatives, Children, Critical Bugs, Links, Vulnerabilities), Slack activity, and the planning sheet. `read` (tracker datasets)
- Claude jobs: completeness re-scored hourly on weekdays 6:10am–8:10pm PT; exec-feedback closure check every weekday early morning. `read`
- The tracker holds 20 datasets, including `exec_feedback`, `milestones`, `bigbet_roster`, `completeness`, `red_risks` and `show_tell`. `read`

</details>

## The Coaching Agent

**In short:** a toggle on the tracker. It colors each Initiative and Big Bet Green, Yellow or Red, working back from GA by Mar 25. P0s set a bet's color; P1s can pull it down one step at most.

<details><summary>Why / how</summary>

- Signals: Red Risks, dates, Epics tagged to releases (none after 86 Dublin), completeness, ticket breakdown, pace, P0 work ahead of P1, dependencies, Blocker bugs, open exec concerns (weighted ×2), and Slack. `read` (Monica, Dec 3; tracker rules)
- Pace rule: 15% done 7 weeks before PP, then +10 points a week up to 85%. `read`
- Phases: PP by Feb 22, at least 4 weeks of PP, weekly checkpoints Nov 30 → Checkpoint 14 on Mar 15. Holiday weeks don't count. `read`
- The scoring matrix is in beta. `read` (Dec 3)

</details>

## Exec feedback

**In short:** Claude writes Asks, Concerns and Decisions from meeting transcripts onto each Initiative. An item closes when the Initiative's Jira write-up clearly covers it, or when a later meeting settles it. The execs are Abhi, Vahe, Chris Petros, Alex Kablanian, Tom Howard and Ara Mahdessian.

<details><summary>Why / how</summary>

- A "Decision" is only for something that was open going into a meeting and decided there. Other exec direction is an "Ask". `read` (tracker `exec_feedback` description, Monica, Nov 30)
- Covered meetings: Q4 planning Oct 28–29, Company Brain deep dive Nov 3, Initiative reviews Nov 4–5, Atlas for All Nov 9/12/16, and the weeklies Nov 30 and Dec 7. `read`
- The AgentOS items are listed on [why AgentOS](#/brain/st-rnd/agentos-why#what-execs-ruled-since). `read`

</details>

## Agentic ops

**In short:** the Playbook's principle is "Agents run the rhythm. People do the work." Quality, Readiness and Status agents read Jira and the bet channels, and the RaNDy bot answers questions.

<details><summary>Why / how</summary>

- People update only Red Risks and Demo Plans. `read` (Playbook Agentic Ops tab)
- The AgentOS channel says "Our agents read this channel too". `read` (Michele, Oct 22)

</details>

<!-- rnd:auto:recaps -->
## Latest from the channels

**In short:** since 2026-12-15: 2 new posts and 0 busy threads in #rnd_q4_agent_os_company_brain; 1 new post and 0 busy threads in #rnd_q4_all_big_bets. Refreshed by the weekly job.

<details><summary>Why / how</summary>

**[#rnd_q4_agent_os_company_brain](https://servicetitan.slack.com/archives/C0C6G940DPE)** `read`
- 2026-12-22 · Mercedes Harris: [Agent OS + Automation Hub Office Hours. Join this Wednesday, 12/23 at 8am Pacific to learn more about Inference engineering using CLI on op…](https://servicetitan.slack.com/archives/C0C6G940DPE/p1797894574551089) · 0 replies
- 2026-12-22 · Mercedes Harris: [Forwarded: 12/21 Atlas for All Recap. Private preview (Atlas & TitanLens): 15 of 24 design partners use Atlas and TitanLens weekly; next we…](https://servicetitan.slack.com/archives/C0C6G940DPE/p1797884749940909) · 0 replies

**[#rnd_q4_all_big_bets](https://servicetitan.slack.com/archives/C0CLLMK9MH6)** `read`
- 2026-12-17 · Monica Brazelton: [Next Q4+ Weekly Meetings are on Monday, January 4. No weekly meetings on Dec 21 or Dec 28. Asks: VPs add or update Red Risks by 12pm PT Wed…](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249) · 0 replies

</details>
<!-- /rnd:auto:recaps -->

## Sources

Live first, then newest first.

- **live** · [Q4+ Delivery tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ): datasets `exec_feedback`, `milestones`, `completeness`
- **live** · [#rnd_q4_all_big_bets](https://servicetitan.slack.com/archives/C0CLLMK9MH6): checkpoint agendas and recaps
- **live (last ~Dec 1)** · [R&D Planning Playbook](https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN): Overview, Agentic Ops and Gates tabs
- **Dec 17** · [Monica: Jan 4 weeklies](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249)
- **Dec 3** · [Monica: Coaching Agent + exec feedback](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796322596004929)
- **Nov 21** · [Monica: tracker tabs](https://servicetitan.slack.com/archives/C0C6G940DPE/p1795218481638589)
- **Nov 21** · [Monica: weekly checkpoint](https://servicetitan.slack.com/archives/C0C6G940DPE/p1795217398906739)
- **Nov 3** · [Michele: Initiatives in Jira](https://servicetitan.slack.com/archives/C0C6G940DPE/p1793682649039529)
