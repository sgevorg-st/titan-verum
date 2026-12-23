# What are the Q4+ dates?

Level 1 · Up: [R&D index](#/brain/st-rnd/index) · Last checked: 2026-12-23 · Refreshed weekly (Tue) · Tags: `read` / `inferred` · Newest source wins

## The story in one screen

- **The window:** Q4+ runs from the scope lock (Nov 9) to the PE Symposium (Mar 24–25, NYC). FY27Q4 officially ends Jan 31. `read`
- **The goal:** every P0 Initiative in GA with real customers before the Symposium. `read` (Dec 10)
- **The releases:** PP ships in 85 Cairo (feature complete Jan 15). 86 Dublin is the latest release for GA (feature complete Feb 12). 87 Edinburgh takes critical fixes only. `read`
- **The showcases:** an R&D checkpoint Feb 1–5, then ET + GM Feb 25–26, then the final internal showcase Mar 1–7. `read`
- **The catch:** older Playbook lines still say "86 Dublin, last release, early March" and "40+ features". The Dec 10 plan replaces them. `read`

## Releases

**In short:** each Epic carries its release as a Fix Version. PP aims at 85 Cairo and GA at 86 Dublin, and 87 Edinburgh is only a backstop. Mobile releases 28 and 29 ship with 86 and 87.

<details><summary>Why / how</summary>

<!-- rnd:auto:milestones -->
**Milestones** · tracker `milestones` v5 (2026-12-10) · `read` · [tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ)

| Date | Milestone |
|---|---|
| 2026-10-30 | Big Bet leads update Initiatives by 11:30; Abhi sets P0 and P1 |
| 2026-11-01 | FY27Q4 starts |
| 2026-11-02 | Initiatives loaded into Jira by 10:00am; Abhi reviews Vision Docs |
| 2026-11-03 | Squad impacts in Jira by 5:00pm |
| 2026-11-04 | R&D-only Q4 review by Big Bet; Vision Docs to ET and GMs |
| 2026-11-05 | Planning sessions with GMs, Sales LT and Comm |
| 2026-11-06 | Abhi previews with Ara and Vahe; Vision Doc feedback due |
| 2026-11-09 | ET review and Q4 Lock; Jira updated by 7:00am |
| 2026-11-16 | Delivery begins |
| 2027-01-31 | FY27Q4 ends |
| 2027-01-15 | 85 Cairo feature complete: aim for Private Preview here |
| 2027-02-12 | 86 Dublin feature complete: the latest release to target for GA |
| 2027-02-22 | Microservices deployed to prod for 86 |
| 2027-02-23 | 86 Dublin Cohort 0 (mobile release 28); UAT on prod Feb 24–26 |
| 2027-03-01 | UAT fix window Mar 1–5; Final Product Showcase (internal) Mar 1–7 |
| 2027-03-05 | 87 Edinburgh feature complete: backstop for critical UAT fixes and slips only |
| 2027-03-15 | 87 microservices on prod (mobile release 29); UAT for 87 Mar 16 |
| 2027-03-21 | 87 Edinburgh rolled out to all customers |
| 2027-03-25 | PE Symposium (Mar 24–25), Q4+ ends: every P0 Initiative in GA, with real customers using it |
<!-- /rnd:auto:milestones -->

- 85 Cairo: feature complete Jan 15, released early Feb; its Jira Fix Version is dated Feb 2. `read`
- 86 Dublin: feature complete Feb 12, Cohort 0 Feb 23, UAT Feb 24–26; its Fix Version is dated Feb 28. `read`
- 87 Edinburgh: feature complete Mar 5, all customers by Mar 21. It isn't a Fix Version in Jira yet. `read`
- Neil Johnson asked teams to align dates with the internal release schedule and the Release Announcement Version. `read` (Dec 9 thread)

</details>

## Planning phases

**In short:** Reflect (Oct 13–20), Vision (Oct 23–Nov 9), Commit (Oct 26–Nov 9), then Delivery (Nov 16–Mar 25). Abhi set P0/P1 on Oct 30. Initiatives were in Jira by Nov 2, and scope locked on Nov 9.

<details><summary>Why / how</summary>

- There are three planning layers: LRP sets direction, the AOP holds the Vision Docs, and a quarterly commit comes every 3–4 months. `read` (Playbook Overview)
- The Oct 13–14 architecture summit sat inside Reflect. Its All-R&D readout was Oct 19. `read` (summit agenda)
- The Monday checkpoints run from Nov 30 to Checkpoint 14 on Mar 15, without Dec 21 and 28. `read`

</details>

## PP and GA rules

**In short:** PP and GA cover the same features and are at most 3 months apart. A P0 without both dates counts as a Red Risk from Dec 14.

<details><summary>Why / how</summary>

- The Gates tab says "plan ~3 months of PP". The Jira tab and the Coaching Agent say at least 4 weeks, with PP by Feb 22. They disagree; the Coaching Agent rule is the one scored. `read`
- The Coaching Agent flags any Epic tagged after 86 Dublin. `read`

</details>

## Dates outside R&D that shape Q4+

**In short:** the ThoughtSpot contract ends Mar 31, 2027, so TitanLens must replace it first. FY28 runs Feb 2027 to Jan 2028.

<details><summary>Why / how</summary>

- ThoughtSpot end date: FY28 vision; Track 1. `read`
- Automation Hub GA Dec 30, Command Center Owner GA Jan 31, Reporting & Analytics Platform GA Jan 31. `read` (FY28 vision)
- The Company Brain is to reach Atlas chat during January, by Feb 1. `read` (Mitul Bhat, #onboarding-agentos-xteam, Dec 21)

</details>

## Sources

Live first, then newest first.

<!-- rnd:auto:sources -->
- **live (data Dec 21)** · [Q4+ Delivery tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ): `milestones`
- **live (last ~Dec 1)** · [R&D Planning Playbook](https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN): Overview, Commit, Gates tabs
- **Dec 10** · [Monica: Q4+ release timeline](https://servicetitan.slack.com/archives/C034QJWR2DP/p1796932256799709)
- **Dec 9** · [Monica: PP/GA ask, #rnd_org](https://servicetitan.slack.com/archives/C034QJWR2DP/p1796768213044889)
- **Nov 11** · [FY28 vision: AgentOS and Analytics](https://docs.google.com/document/d/1KIfEsLoCKxQuqj6GPfln59i0ye_3fxrpg2Woe5ZPxNk/edit)
- **Oct 14** · [Summit Track 1: TitanLens review + governance readout](https://claude.ai/artifact/6DNTFizmRmiUEzjVUDika5?sk=2fmmGpIm7Kq92IYJQ3xBUQ): ThoughtSpot end date
- **Oct 13** · [Arch summit agenda](https://docs.google.com/document/d/1lRl2JmwZ9YntvxhtIxU0b1-uPM0SJ8XIo9tQpTOI_50/edit)
<!-- /rnd:auto:sources -->
