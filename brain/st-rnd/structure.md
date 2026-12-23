# How is R&D work broken down, from priority to Story?

Level 1 · Up: [R&D index](#/brain/st-rnd/index) · Last checked: 2026-12-23 · Tags: `read` / `inferred` · Newest source wins

## The story in one screen

- **The top:** 9 priorities set in the FY28 plan. 6 are Big Bets and 3 are Core Platform; each has Vision Doc owners and a share of R&D capacity. `read`
- **The unit of commitment:** an Initiative in the FY27 Jira space. It is one quarter's shippable outcome, shipped in two phases: Private Preview (PP), then GA. `read`
- **The unit of work:** one Epic per squad that touches the Initiative, each tied to one release. Stories under it move with GitHub activity, and status rolls up. `read`
- **AgentOS & Analytics today:** 4 live Initiatives. FY27-949 "Atlas – Path to GA" carries the Company Brain. `read`
- **The catch:** the sources don't agree on what AgentOS is. The Playbook calls it Core Platform; the tracker and the exec feedback call it a Big Bet. `read`

## The 9 priorities

**In short:** 6 Big Bets and 3 Core Platform priorities. Each has named Vision Doc owners, a capacity share (10% for most), and a public `#rnd_q4_<bet>` channel.

<details><summary>Why / how</summary>

| # | Priority | Kind | Vision Doc owners | Capacity | Channel |
|---|---|---|---|---|---|
| 01 | Enterprise | Big Bet | Girish Chander, Dmitry Pugachev (GM Alex Kablanian) | 10% | #rnd_q4_enterprise_org_hub |
| 02 | Simplicity & Onboarding | Big Bet | Girish Chander, Vincent Payen | 10% | #rnd_q4_simplicity-onboarding |
| 03 | Max | Big Bet | Vincent Payen, Tamar Rosati, Shwetabh Mittal | 10% | #rnd_q4_max |
| 04 | Trades: Comm+ · Roofing/Exteriors · Landscaping · Pest/Property Care · Resi | Big Bet | Shwetabh Mittal, Alex Kablanian, Tamar Rosati, Nina Katsman, Kiran Palan, Mihir Vaidya | 15% together | #rnd_q4_comm · _roofing_exteriors · _landscaping · _pest_property_care (Resi: none) |
| 05 | Homh | Big Bet | Sameer Mahmood, Kalpana Jogi | 3% | #rnd_q4_homh |
| 06 | AgentOS & Analytics | Core Platform | Ankur Bhatt, Parag Kulkarni (GM/sponsor Vahe Kuzoyan) | 10% | #rnd_q4_agent_os_company_brain |
| 07 | Software Factory | Core Platform | Nick Naaman | 10% | #rnd_q4_software_factory |
| 08 | Reliability | Core Platform | Dmitry Pugachev, Kalpana Jogi, Adam Leisring | 10% | #rnd_q4_reliability |
| 09 | Unified Platform | Big Bet | Kiran Palan | 10% | #rnd_q4_unified_platform |

- Table rows come from the tracker's `bigbet_roster` dataset (Dec 11). Big Bet vs Core Platform comes from the Playbook Overview. `read`
- Monica's Jan 4 agenda puts Unified Platform in the 11am Core Platform session, not the 10am Big Bets one. The Playbook lists it as a Big Bet. `read` ([Monica, Dec 17](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249))
- The roster lists 13 values (Trades split, Resi added Nov 17). The Playbook Jira tab lists 9, with Trades as one value. `read`
- #rnd_q4_all_big_bets is the central channel. #rnd_q4_calling_telephony_va is "related" but isn't a bet. `read`

</details>

## Initiatives

**In short:** an Initiative is "a shippable business outcome delivered in two phases: PP and GA". PP and GA cover the same features. Abhi marks each one P0 (committed) or P1 (if capacity allows). Scope froze at the Q4 Lock on Nov 9.

<details><summary>Why / how</summary>

- Definition: Monica, Nov 21. P0/P1 and the Q4 Lock: Playbook Commit tab. `read`
- Required fields: Big Bet (exactly one), Owner (the PM DRI), Persona, Trades, Target Delivery Quarter = FY27Q4, Target Delivery Release PP, and Target Delivery Release GA. An Engineering DRI field is "to add". `read` (Playbook Jira tab)
- The Context Description has these sections: Value Prop (FOR/WHO/IS/THAT), In/Out of Scope, KPIs, Pricing & Packaging, Onboarding, Patent/Compliance. `read`
- Jira Automation creates the Initiative Tasks. The Playbook Jira tab lists 4 (PP, KPIs, UX Design, GTM); the tracker lists 5 (adds GA). They are not scored for now (Monica, Dec 1). `read`
- PP and GA must be at most 3 months apart and meet the PP/GA gates. From Dec 14, a P0 with no PP or GA date counts as a Red Risk. `read` (Monica, Dec 9; Michele, Dec 1)

</details>

## Epics and Stories

**In short:** each squad an Initiative touches gets one Epic under it. The Epic's parent is the Initiative and its Fix Version is the release it ships in. Domain-team work joins the same way, as child Epics, with "depends on" links to other Initiatives.

<details><summary>Why / how</summary>

- "1 Epic = 1 release." Stories, Dev Tasks and Bugs sit under the Epic. GitHub activity moves Stories, and status rolls up to the Epic and then the Initiative. `read` (Playbook Jira and Agentic Ops tabs)
- One Epic per impacted squad. `read` (Michele, Nov 3)
- Domain teams add child Epics under the Initiative, with "depends on" links. `read` (Mercedes, Nov 6)
- The Coaching Agent flags any Epic tagged to a release after 86 Dublin. `read` (tracker rules)

</details>

## The AgentOS & Analytics Initiatives

**In short:** four are live as of Dec 9. FY27-949 carries Atlas and the Company Brain, 951 carries insights, 953 carries the reporting platform, and 1511 carries infra. Two from November (950, 952) dropped out, and 949 was renamed.

<details><summary>Why / how</summary>

| Initiative | Name (Dec 9) | PM / DRI | Completeness |
|---|---|---|---|
| [FY27-949](https://servicetitan.atlassian.net/browse/FY27-949) | Atlas – Path to GA (was "Atlas Persona Expansion") | Daniel Ho / Ankur Bhatt | semi-complete (Dec 2) |
| [FY27-951](https://servicetitan.atlassian.net/browse/FY27-951) | Auto Insights & Recommendations | Stephen Hammill (PM since Dec 9) / Arman Zakaryan | complete |
| [FY27-953](https://servicetitan.atlassian.net/browse/FY27-953) | Reporting Platform & Analytics 3.0 | Khachik Tadevosyan / Sumanth Jain | complete |
| [FY27-1511](https://servicetitan.atlassian.net/browse/FY27-1511) | AgentOS infrastructure support | Nawazikram Mohammed | — |

- Initiatives and owners: Michele, Nov 3, and Mercedes, Dec 9. Completeness: the tracker's `completeness` dataset. `read`
- FY27-950 External Data Ingestion moved from P1 to "Under Exploration" on Nov 10 (Parag). It is off the Dec 9 list. `read`
- FY27-952 Recommendation and Insight Lifecycle is off the Dec 9 list. `read`
- The squads are Agent OS, Data Platform & Reporting, and Titan Intelligence. `read` (Nov 3)
- FY27-1511 belongs to the bet by its name only. `inferred`
- FY27-921 (API v3/MCP) is tagged AgentOS on two exec items and Enterprise on the rest. `read`

</details>

## Sources

Live first, then newest first.

<!-- rnd:auto:sources -->
- **live (data Dec 21)** · [Q4+ Delivery tracker](https://claude.ai/artifact/3ByjvSfnxTxbuHmU8uBD7o?sk=vkNEc61dbXK1xtU2HIDXPQ): `bigbet_roster`, `completeness`
- **live (last ~Dec 1)** · [R&D Planning Playbook](https://claude.ai/artifact/MWDE2iwc3cbq3VeJKdxBRN): Overview, Commit and Jira tabs
- **live (since Oct 2)** · [#rnd_q4_agent_os_company_brain](https://servicetitan.slack.com/archives/C0C6G940DPE)
- **Dec 17** · [Monica: Jan 4 weeklies](https://servicetitan.slack.com/archives/C0CLLMK9MH6/p1797532251502249): sessions by priority
- **Dec 9** · [Mercedes: current Initiatives](https://servicetitan.slack.com/archives/C0C6G940DPE/p1796769840679649)
- **Dec 9** · [Monica: PP/GA ask, #rnd_org](https://servicetitan.slack.com/archives/C034QJWR2DP/p1796768213044889)
- **Nov 21** · [Monica: weekly checkpoint](https://servicetitan.slack.com/archives/C0C6G940DPE/p1795217398906739)
- **Nov 10** · [Parag: FY27-950 to exploration](https://servicetitan.slack.com/archives/C0C6G940DPE/p1794270788224149)
- **Nov 6** · [Mercedes: domain-team Epics](https://servicetitan.slack.com/archives/C0C6G940DPE/p1793987728080219)
- **Nov 3** · [Michele: Initiatives in Jira](https://servicetitan.slack.com/archives/C0C6G940DPE/p1793682649039529)
<!-- /rnd:auto:sources -->
