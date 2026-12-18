# Releases

Up: [How the team works](#/brain/st-ai-team/index)

## titan-lens

Continuous: every merge flows on its own.

merge → QA → stage, 60 min soak (a timer, no approver) → prod, one approval per org at the prod gate

- Approval is on the `prod-release-<org>` GitHub environments: ST, ST Corp and Aspire all use the same reviewer group, `titan-lens-release` (Aspire moved off `titan-lens-release-aspire`, seen 2026-12-18). `observed`
- ST Corp (stc) has `prod: false`: it stops at stage. `config`
- ST prod no longer waits for the qa-e2e suite (temporary, set 2026-12-15 to ship 0.1.2984 while qa-e2e was red). `config`
- Aspire prod also no longer waits for qa-e2e (temporary, titan-lens#3566, 2026-12-17: QA warehouse rejects statements). `config`
- Prod window: Mon–Sun 00:00–23:59 PT, i.e. 24×7 (was Mon–Fri 09:00–16:00 PT until 2026-12-17). `config`
- No freeze in its config, unlike agentos: check with Nick before shipping during a company freeze.

Sources: titan-lens@27e8a478eb `.iac/environments.yaml` (`release_lanes`), repo environments API

## agentos

Weekly train:

| When (Yerevan time, UTC+4) | Step |
|---|---|
| Tue 05:00 | merge cutoff (Mon 17:00 PT) |
| Tue 10:00 | cut to stage |
| Thu 05:00 | go/no-go; stage E2E must be green |
| Thu–Fri 09:00–17:00 | 30 min canary on next, then prod |

- Two different people approve the two gates.
- Hotfix: `/hotfix vX.Y.Z`. Rollback: feature flag first, then the "Rollback Prod" workflow.
- You join the release and duty rotations after your first shipped change.

Sources: agentos@68e5de7 `.github/release-policy.json`, `docs/runbooks/release-captain.md`

## AIS (assist-interaction-service)

Branches, not a train: dev → stage → master, each push deploys one ring; prod is a manual run.

| Branch | A push deploys to |
|---|---|
| `dev` | QA |
| `stage` | stage |
| `master` (default) | next; prod only by a manual `cd-prod` run, which refuses any other branch |

- PRs into all three run the PR checks. `config`
- Work lands on `dev`; `dev` → `stage` and `stage` → `master` move by PR (e.g. #881, #867). Some fixes go straight to `master`. `observed`
- The prod environment has no approval rule. `config`

Sources: assist-interaction-service@f3f8ebedd2 `.github/workflows/pr.yaml:3-8`, `cd-qa.yaml:3-6`, `cd-stage.yaml:3-6`, `cd-next.yaml:3-6`, `cd-prod.yaml:3-4,20`; repo environments API; master and stage first-parent history

## Year-end freeze

Every year, mid-December to early January: no prod deploys. agentos sets the dates in `.github/release-policy.json`; exceptions need a pre-mortem plus VP approval.

- 2026: frozen 2026-12-19 → 2027-01-06. With Thu–Fri deploy days, the last agentos prod day is Fri 2026-12-18 and the next is Thu 2027-01-07. `config` agentos@7b3280f68e `.github/release-policy.json`

## When is it done

Proposed, not final (Mehmet, Mahesh):
- unit and integration tests in the PR
- E2E cases added; no E2E or eval regression
- checked on stage and prod against a real tenant
- feature flag on for at least one prod tenant
