# L1 · Releases and environments: where code runs, and when a version gets there

Layer 1 · Up: [L0 Landscape](#/brain/st-tech/l0-landscape) · Next to: [L1 Platforms and traffic](#/brain/st-tech/l1-platforms) · Last checked: 2026-12-17 · Terms: [glossary](#/brain/st-tech/glossary) · Schedule: [Internal Release Schedule](https://docs.google.com/spreadsheets/d/1FKKdyaSMrVj-FSO3VBD0O5Tj1B-XbuN8WxWN6OPyklo/edit?gid=0#gid=0) (`sheet`)

*Tags: `code` = read in a repo on main; `sheet` = the release schedule spreadsheet; `inferred` = put together from code, not stated in it.*

## Start here

**The pieces**

- **Two infrastructures.** ServiceTitan runs on two separate setups:
  - **the monolith:** `go`, the core product, one big app (repo `servicetitan/app`);
  - **Platz:** ST's newer platform, where newer services such as AIS, agentos and TitanLens each run on their own.
- **Environment:** one full running copy of the software, with its own data, settings and logins. Test copies are kept apart from production.
- **Ring:** Platz's name for an environment: `qa`, `stage`, `next`, `prod`. A change goes to the safer rings first, then outward.
- **Subscription:** an Azure account with its own bill and access rules. Each Platz service has three (devtest, stage, prod), and each ring lives in one of them.
- **Stamp:** one Kubernetes cluster running a Platz service. One stamp can host several rings.
- **Tenant:** one customer company and its database.
- **Swimlane:** a pool of monolith servers for a group of tenants. The tenant's database server decides which pool.
- **Release:** a numbered, named version of the monolith (84 Berlin, 85 Cairo), about one a month. It is built from a **release branch** (also called RC, release candidate), e.g. `85cairo`.
- **Cohort:** a group of swimlanes that gets a new release together, smallest groups first.
- **Go/No-Go:** the yes-or-no call before each cohort gets the release. "Go" means it rolls out that night. "No-go" means the cohort waits and later dates slip (e.g. 80 Xanthe Cohort 4 slipped a day, "Delayed due to EST-13583"). People make the call; in code a "go" is the cohort's release-step PR being opened and merged. `sheet`, `code` k8s-prod-v2@95753e0 `.github/workflows/`

**How they relate**

- A monolith release climbs its own ladder: feature-branch QA env → int (one per release) → stage → next → prod, cohort by cohort.
- Each Platz service climbs its rings on its own schedule: qa → stage → next → prod. Not every service has every ring.
- The two ladders are wired rung to rung: each monolith environment calls exactly one Platz ring (below).
- Each environment has its own login server, so an account exists only in the environment where it was created.

## The two ladders side by side

```
monolith env (servicetitan/app)                          calls this Platz ring
──────────────────────────────────────────────────────   ─────────────────────────────
QA env       one per feature branch    dev-qa cluster  →  qa     (devtest subscription)
int-<NN>     one per release branch    dev cluster     →  qa     (devtest)
stage        shared, own tenants       stage cluster   →  stage  (stage)
next         RC from Cohort 0          prod cluster    →  next   (prod subscription)
integration  RC, API partners' tenants prod cluster    →  integration / prod
go (prod)    cohorts 0→6, pilots pools prod cluster    →  prod
practice     master, own tenants       prod cluster    →  prod
```

- Every monolith environment is a **full copy of the stack** (web, api, workers, router, token server, BFF, Kafka, Redis), not a shared one. `code` k8s-dev@c48ba09 `servicetitan-int/int-85cairo/`, k8s-dev-qa-v2@b20d58d `qa-env/app/qa-82cpb/`
- **Ring pairing is fixed in config:** each monolith env's router and settings name the Platz ring it calls, e.g. AIS: int → `ais.westus2-01.qa.devtest…`, stage → `…stage.stage…`, next → `…next.prod…`, prod and practice → `…prod.prod…`. `code` k8s-dev@c48ba09 `int-85cairo/router/web.yaml`; k8s-stage@fdf9876 `servicetitan-router/`; k8s-prod-v2@95753e0 `servicetitan-next-v2/`, `servicetitan-practice-v2/`, `servicetitan-router/go-wus2-v2/web.yaml`
- **Platz host format:** `<service>.<stamp>.<env>.<subscription>.<service group>.srv.{st.dev | servicetitan.com}`. `code` same files

## Release train

- **Names:** a number plus a name, A→Z then cities: 77 Ursa, 78 Vega, 79 Wasat, 80 Xanthe, 81 Yildun, 82 Zenith, 83 Athens, 84 Berlin, 85 Cairo, 86 Dublin. `sheet`
- **Cadence:**
  - 67 Kuiper–77 Ursa: quarterly majors, each followed by minors .1–.3. Minors end at 77.3 Ursa (Feb 2026). `sheet` (Minor Release Schedule)
  - From 79 Wasat (Jun 2026): about one major a month, with overlapping branches (85 Cairo is cut while 84 Berlin rolls out). Customer features that need enablement follow the monthly GTM train. `sheet`
  - **84CE:** an extra 84 cut (branch Dec 4, cohorts Jan 7–11). `k8s-dev` has an `int-84-1berlin` deployment, likely its int. `sheet`, `inferred`
- **Release branch names** are the lower-case release, e.g. `85cairo`; the RC image is `servicetitan/85cairo`. `code` k8s-dev@c48ba09 `int-85cairo/servicetitan/swimlanes/automation/image-repositories.yaml`

**One release, step by step** (85 Cairo, planned; the sheet marks 82–86 "DRAFT, dates will change")

| Step | 85 Cairo | What happens where |
|---|---|---|
| Create release branch | Wed Dec 2 | `85cairo` cut from `master` in `servicetitan/app` |
| Int environment setup | Thu Dec 3 | new `int-85cairo` deployment; the creating PR landed Dec 3 (`code` k8s-dev commit `fcfe821`) |
| PM planning kickoff | Fri Dec 11 | |
| Schema freeze | Wed Jan 13 | no more DB schema changes on the branch |
| Feature complete | Fri Jan 15 | no more feature changes |
| Staging env setup · upgrade stage to release branch | Tue Jan 19 | stage gets the RC |
| Regression testing | Jan 20–22 | on stage |
| Release notes draft | Mon Jan 25 | |
| **Next & Integration · Cohort 0** | Tue Jan 26 | next, integration and non-real tenants get the RC |
| Go/No-Go Cohort 1 | Thu Jan 28 | then 2 and 3 (Feb 1), 6, 4, 5 (Feb 2) |
| **Branch merge and pool switch** | Wed Feb 3 | RC merged to `master`; pilots pools retired; next and integration back to `master` |
| Practice | Fri Feb 5 | practice env updated (`inferred` from name) |

- **Deploy windows:** Next and Cohorts 0–5 10 PM–2 AM PT; Cohort 6 (Australia) 5–9 AM PT, same build as Cohort 3. `sheet`
- **Code shows the train moving:** Next/Integration switched to `82zenith` Oct 26, back to `master` Nov 3, `83athens` Dec 1, `master` Dec 8, `84berlin` Dec 14. Matches the sheet's Cohort 0 dates. `code` k8s-prod-v2 commits on `servicetitan-next-v2/servicetitan/swimlanes/automation/image-repositories.yaml`
- **Now (Dec 17):** 84 Berlin is mid-rollout: Cohorts 4 and 5 Go/No-Go today, pool switch Dec 18. Prod pilots and next run `84berlin`. 85 Cairo is on its int. `sheet`; `code` k8s-prod-v2@95753e0 `prod-wus2/servicetitan/automation/image-repositories.yaml`

**Upcoming** (`sheet`, planned)

| Release | Branch | Cohort 0 | Pool switch |
|---|---|---|---|
| 84 Berlin | Oct 23 | Dec 13 | Dec 18 |
| 84CE | Dec 4 | Dec 27 | Jan 12 |
| 85 Cairo | Dec 2 | Jan 26 | Feb 3 |
| 86 Dublin | Jan 4 | Feb 23 | Mar 1 |

## Cohorts and swimlanes (prod)

| Cohort | Swimlanes | Tenants (`sheet`, Sep 24 2025) |
|---|---|---|
| 0 | `default`, `unreal` | non-real tenants (8,910) |
| 1 | `swl9` | 1.3% · Titan Insiders, early drops |
| 2 | `swl3` | 8.2% |
| 3 | `swl6`, `ob1` (onboarding) | 18.1% · incl. testing tenants |
| 6 | `swlaus1` | 0.9% · Australia |
| 4 | `swl4`, `swl5` | 21.1% |
| 5 | `vip`, `swl7`, `swl8`, `swl10`, `unreal2` | 50.4% |

- **Lane → cohort is in code:** each lane's main pool takes its image from `servicetitanprod/master-cohort<N>`; the mapping above matches the sheet. `code` k8s-prod-v2@95753e0 `prod-wus2/servicetitan/go/swimlanes/kustomization.yaml`
- **A tenant's lane** = its database server's pool (see [swimlane](#/brain/st-tech/glossary#swimlane)).

## How a release moves through prod

Each step is a GitHub workflow in `k8s-prod-v2` that opens a PR; a human merges; [Flux](#/brain/st-tech/glossary#flux) applies it. They are started from the deploy dashboard or a release orchestrator (workflow comments and inputs). `code` k8s-prod-v2@95753e0 `.github/workflows/release-step-*.yaml`, `cohort-release.yaml`

- **Two pools per lane:** every lane `X` has a twin `X-pilots`. The router sends tenants on its `pilots` list to the pilots pool. `code` `prod-wus2/servicetitan/go/swimlanes/` (`*-pilots`), `servicetitan-router/go-wus2-v2/web.yaml` (`/etc/haproxy/pilots`)
- **Cohort 0:** `new-pool-update` points the pilots image repo at the RC branch and sets the new master and tenant model versions; `haproxy-update cohort0` turns pilots on; `next-integ` moves next and integration to the RC.
- **Cohorts 1–5:** `pilots-deploy` puts the latest prod-built RC image on all pilots lanes. For any cohort, `cohort-release` scales pilots out and the old pools down (or back). `worker-upgrade-mq` runs 20–40 upgrade workers in `default-pilots` during the release.
- **Pool switch:** `haproxy-update pool-switch` takes pilots down; `old-pool-update` moves the main pools to the new tag from `master`; `next-integ` moves next and integration back to `master`.
- **Moving tenants onto pilots** cohort by cohort is the pilots list; what fills it is not in this repo. `inferred`
- **Brakes:** `flux-moratorium-toggle` suspends image automation in prod; every PR raises a [CNG ticket](#/brain/st-tech/glossary#cng).

## Environment ladder

| Env | Where · config | Runs | Tenants | Who deploys, how |
|---|---|---|---|---|
| Local | your machine | your branch | whatever env you point it at | you |
| **QA env** | dev-qa cluster · k8s-dev-qa-v2 `qa-env/app/qa-<name>/` (~150) | one feature branch, e.g. `servicetitan/82zenith` | its own | created by Sistr commands (folder README); Flux image automation |
| **int-&lt;release&gt;** | dev cluster · k8s-dev `servicetitan-int/int-<NN><name>/` (14 live, oldest `int-76-3tadpole`) + k8s-dev-srv-v2 `apps/*/int-<NN><name>/` | lane `default` = `master` builds; lane `rc` = the release branch | `dbint5`/`dbint15` → default; `dbint6`/`dbint16` → rc | a PR made from k8s-dev-srv-v2 `templates/int/template.ps1`; then Flux picks the newest tag every 5 min |
| **stage** | stage cluster · k8s-stage `servicetitan/`, `stage.servicetitan.com` | lanes `default` (`servicetitanstage/master`), `pilot`, `default-pilots`, `minor1–3`, `hotfix` | `dbstg*` servers, each mapped to a lane | Flux image automation per lane; release steps "upgrade staging" |
| **next** | prod cluster · k8s-prod-v2 `servicetitan-next-v2/`, `next.servicetitan.com` | RC from Cohort 0 to pool switch, else `master` | its own (`tenants-next`) | `release-step-next-integ` PR |
| **integration** | prod cluster · `servicetitan-integration-v2/`, `integration-api.servicetitan.com` | same as next | `dbapitest*` (API partners' test tenants) | same workflow |
| **go (prod)** | prod cluster · `prod-wus2/servicetitan/go/` | per cohort, see above | real customers | release steps above |
| **practice** | prod cluster · `servicetitan-practice-v2/`, `practice.servicetitan.com` | `servicetitanprod/master` | its own (`tenants-practice`) | Flux |

`code` k8s-dev@c48ba09, k8s-dev-srv-v2@7cc6039, k8s-dev-qa-v2@b20d58d, k8s-stage@fdf9876 `servicetitan-router/stage-wus2/base-config.yaml` (`dbServersLocation`), k8s-prod-v2@95753e0

- **Monolith builds aren't GitHub Actions:** the image metadata names a TeamCity project (`Services_ServiceTitan_DockerImageBuildAndPublishDevelopment`); `servicetitan/app` has no build workflow. Flux only picks the newest `^1.0.0` tag from each lane's image repo. `code` k8s-dev@c48ba09 `int-85cairo/servicetitan/instances/values/base.yaml`; app@b5940dc192 `.github/workflows/`
- **Identity per env:** each has its own login server (`login-85cairo.st.dev`, `login-stage…`, `login-next…`, `login-integration…`, `login-practice…`) and ium-identity-config has a folder per ring: `dev`, `stage`, `integration`, `next`, `practice`, `go`. `code` ium-identity-config@99d8518 `config/`

## Platz rings and how services ship

| Ring | Subscription | Used by |
|---|---|---|
| `qa` | devtest | every Platz service; int and QA envs call it |
| `sandbox` | devtest | titan-lens |
| `stage` | stage | monolith stage calls it |
| `next` | prod | AIS, agentos: "the monolith's Next release ring … production, just a narrower tenant set" |
| `prod` | prod | go and practice call it |

`code` agentos@0157b05 `.iac/environments.yaml` (SKY-480 comment), assist-interaction-shared-iac@cdaef75 `.iac/environments.yaml`, titan-lens@5a4d87d `.iac/environments.yaml`

The three AI repos ship themselves with GitHub Actions, not Flux, each on its own schedule (not the monolith train):

- **AIS:** push to `dev` → qa, `stage` → stage, `master` → next; prod is a manual run. `code` assist-interaction-service@f3f8ebe `.github/workflows/cd-{qa,stage,next,prod}.yaml`
- **agentos:** push to `master` → qa; stage, next and prod by manual run, behind a `prod-approval` gate and a deploy window. `code` agentos@0157b05 `.github/workflows/deploy-qa.yaml`, `promote-to-{stage,prod}.yaml`, `deploy.yaml`
- **titan-lens:** `master` build → qa → 🚀 Release promotes images to stage → one "Lane stage" per org (deploy, smoke, soak) → "Lane prod" once soaked. `code` titan-lens@5a4d87d `.github/workflows/deploy-qa.yaml`, `release.yaml`, `release-lane-{stage,prod}.yaml`

## Where the AI stack sits

| Service | qa | sandbox | stage | next | prod | Int / QA logins in its qa config |
|---|---|---|---|---|---|---|
| [AIS](#/brain/st-tech/l3-ais) | ✓ | – | ✓ | ✓ | ✓ | trusts int `78vega`, `80xanthe`, `81yildun` and QA env `qa-ti-atlas-eh` |
| [agentos](#/brain/st-tech/l3-agentos) | ✓ | – | ✓ | ✓ (`login-next`) | ✓ | gets tokens from int `79wasat` (chaos, contract tests) and `82zenith` (AR invoice) |
| [TitanLens](#/brain/st-tech/l3-titanlens) | ✓ | ✓ | ✓ | – | ✓ | trusts exactly named logins (`76-3tadpole`, `80xanthe`, `81yildun`; sandbox also `82zenith`), no `login-*` patterns; default `76-3tadpole` |

`code` assist-interaction-service@f3f8ebe `src/Host.Web/appsettings.QA.json`; agentos@0157b05 `.iac/tf/modules/stamp/helm-release.tf`, `app-config.tf`; titan-lens@8dd9c77 `.iac/tf/stamp.tf` (`ium_trust`, `default_issuer_by_deployment`)

- **TitanLens stamps are per organization:** `wus201` (qa = Aspire, sandbox = ST), `wus2-stc01` (ST Corp: qa, stage), `wus2-fr01` (FieldRoutes: qa), `wus2-st01` (ST: stage, prod), `wus2-asp01` (Aspire: stage, prod). `code` titan-lens@5a4d87d `.iac/environments.yaml`
- **TitanLens qa/sandbox sign in through an int deployment:** default `login-76-3tadpole.st.dev`; `qa/wus2-stc01` uses `login-81yildun.st.dev`. An account only exists where it was created, so a user from another int sees access errors.
- **TitanLens trusts logins by name, not pattern:** qa and sandbox list tadpole, xanthe and yildun as issuers; sandbox adds `login-int-82zenith` (Reporting Embedded's dev login, for the embed provisioning API). Deployed stamps take no `login-*` patterns, because every qa/sandbox stamp reaches real data. A role-passthrough deployment trusts only its own default issuer. `code` titan-lens@8dd9c77 `.iac/tf/stamp.tf` (`ium_trust_dev`, `ium_trust_effective`)
- **Atlas in a monolith env** reaches the AIS of the paired ring, through that env's router. `code` see "In one look"

## Test tenants

- **Every monolith env has its own Tenant Management app ("tenants")**, from `servicetitan/admin` (`apps/TenantManagement`, team `tenant-management`): `tenants.servicetitan.com` (prod), `tenants-next`, `tenants-practice`, `tenants-stage-*` per stage lane, `tenants-<release>.service.st.dev` per int. `code` k8s-prod-v2@95753e0 `prod-wus2/apps/admin-portal/`, k8s-stage@fdf9876 `apps/admin-portal/`, k8s-dev-srv-v2@7cc6039 `apps/admin-portal/`
- **In an int** (e.g. [tenants-85cairo](https://tenants-85cairo.service.st.dev/tenants)): runs in `admin-portal-int-85cairo`, behind OAuth. It drives that int's own monolith API (`https://api-85cairo.st.dev`) and login (`login-85cairo.st.dev`). `code` k8s-dev-srv-v2@7cc6039 `apps/admin-portal/int-85cairo/tenants.yaml`, `base-config-admin.yaml`; admin@5a03e8c `apps/TenantManagement/src/TenantManagement/Startup.cs` (`StApiUrl`)
- **Actions:** create (attach, from a template tenant, on a DB node), clone, move to another node, reset, change schema, lock, activate, sample data. `code` admin@5a03e8c `Controllers/TenantActionController.cs`, `Dto/TenantAction/CreateTenantModelDto.cs`
- **Which code a test tenant runs** = its DB server's lane: in `int-85cairo`, `dbint6`/`dbint16` tenants get the `85cairo` RC, `dbint5`/`dbint15` tenants get `master`. Moving a tenant to another node changes its lane. `code` k8s-dev@c48ba09 `int-85cairo/router/base-config.yaml`; `inferred` for move
- **Stage tenants** live on `dbstg*` servers. Stage's tenants app offers one "restore from" source, `xray`; no stage config points at an int. `code` k8s-stage@fdf9876 `apps/admin-portal/stage/tenants.yaml` (`ApplicationsEnvironments`)
