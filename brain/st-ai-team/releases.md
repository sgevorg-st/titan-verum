# Releases

Up: [How the team works](#/brain/st-ai-team/index)

## titan-lens

Continuous: every merge flows on its own.

merge → QA → stage, 60 min soak (a timer, no approver) → prod, one approval per org at the prod gate

- Approval is on the `prod-release-<org>` GitHub environments: ST and ST Corp use `titan-lens-release`, Aspire uses `titan-lens-release-aspire`. `observed`
- ST Corp (stc) has `prod: false`: it stops at stage. `config`
- ST prod no longer waits for the qa-e2e suite (temporary, set 2026-12-15 to ship 0.1.2984 while qa-e2e was red). `config`
- Prod window: Mon–Fri 09:00–16:00 PT = 21:00–04:00 Yerevan time (UTC+4). `config`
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

## Year-end freeze

Every year, mid-December to early January: no prod deploys. agentos sets the dates in `.github/release-policy.json`; exceptions need a pre-mortem plus VP approval.

## When is it done

Proposed, not final (Mehmet, Mahesh):
- unit and integration tests in the PR
- E2E cases added; no E2E or eval regression
- checked on stage and prod against a real tenant
- feature flag on for at least one prod tenant
