# ST tech

How ServiceTitan's systems fit together, top-down, in layers. The source of truth is the latest code on each repo's main branch. Docs and READMEs are only hints.

## Pages

| Layer | Page | What it shows |
|---|---|---|
| L0 | [Landscape](#/brain/st-tech/l0-landscape) | ST's products and who uses them |
| L1 | [Platforms and traffic](#/brain/st-tech/l1-platforms) | the two infra worlds, gateways, how traffic gets in, where identity and AI run |
| L1 | [Releases and environments](#/brain/st-tech/l1-environments) | the monolith release train, cohorts, the env ladder (QA → int → stage → next → prod), Platz rings, test tenants |
| L2 | [Identity](#/brain/st-tech/l2-identity) | login, tenants, permissions, and how AIS and agentos use them |
| L2 | [AI area](#/brain/st-tech/l2-ai) | Atlas, agentos and TitanLens: services, models, tracing, and where AI state lives |
| L3 | [AIS](#/brain/st-tech/l3-ais) | Atlas's API inside: how a message is saved, queued, routed to an assistant and pushed back |
| L3 | [agentos](#/brain/st-tech/l3-agentos) | its services, where a turn runs, what it loads, calls and writes back |
| L3 | [TitanLens](#/brain/st-tech/l3-titanlens) | the service's capability areas and how they call each other |
| L3 flow | [TitanLens delivery](#/brain/st-tech/l3-titanlens-delivery) | how a subscription email is planned, scoped, rendered, queued and sent; opt-out |
| — | [Glossary](#/brain/st-tech/glossary) | every tool and term on the maps, with links |

## The method in one line

**Code is the truth, layers give the zoom, every fact carries its proof, and a routine keeps it current.**

## 1 · Truth

- **Only code goes on a diagram.** Every box and arrow cites `repo@commit file`, on the main branch. Hover to see it, click to open it on GitHub.
- **Docs are hints, never facts.** A doc-only claim stays in text, tagged `doc`, until code confirms it.
- **No open questions per layer.** A layer is done when everything it shows is answered from code.
- **Tags on facts:**
  - `code`: verified in a repo.
  - `live`: seen in production (e.g. public DNS), in no repo.
  - `doc`: written only; never drawn.

## 2 · Layers

| Layer | Question it answers | A box is | An arrow means | Size |
|---|---|---|---|---|
| **L0 · Landscape** | What does ST offer, to whom? | a product or user group | "uses" | ~10–15 |
| **L1 · Platforms** | Where do things run, how does traffic get in? | a runtime world, gateway or shared platform | a network path | ~20–30 |
| **L2 · Area** | How does one area work inside? (Identity, AI) | a deployable service | a call or event | ~10–20 |
| **L3 · Service** | How does one service work inside? | a module, queue or store | data flow | ~10–15 |

- **One question per layer.** If a box answers a different question, it belongs on another layer.
- **L3 flows:** a service's L3 page shows its areas; one path through it (e.g. scheduled delivery) gets its own flow page under it.
- **Stores go by who uses them:**
  - shared across products → L1 (Snowflake, Kafka, SQL Server);
  - shared within one area → a thin Data band on that area's L2;
  - private to one service → L3.
- **Depth follows ownership:**

| Area | Layers | Why |
|---|---|---|
| AI-team pieces: Atlas (AIS, `ti-assist-fe`), `agentos`, `titan-lens` | L0–L3 | owned by the team; where the work happens |
| What they depend on: Identity, Data | L0–L2 | needed to change the AI pieces safely |
| Everything else in ST | L0–L1 | stay on top of the big picture |

## 3 · Consistency across layers

- **Arrows = caller → callee.** When data flows back, the label says so ("reads", "pushes events").
- **Same order everywhere:** users and products run left to right in L0's order (Office staff, Technicians, Integrators, Multi-company owners, Aspire, FieldRoutes · ServiceTitan, Public API, Enterprise Hub, Atlas, TitanLens, Marketing · Fleet Pro).
- **Same names everywhere:** a product means the same set of pieces on every layer.
- **Every product breaks down:** each L0 product maps to at least one L1 box; pick it in L1's product lens to see which.
- **Every box belongs:** each L1 box belongs to a product or is marked shared.
- **Linked up and down:** each page links to its parent and its zoom-ins; a box click goes down a layer or to its glossary entry.
- **One look:**
  - orange = users;
  - blue = AI-team pieces;
  - green = identity;
  - dashed = platform or outside ST.
- **One glossary** for all layers.

## 4 · Freshness

- **Every cited file is watched** (`jobs/tech-map/watch.json`): Monday, Wednesday and Friday for everything, Tuesday and Thursday for the AI pieces and their dependencies.
- **Script first, model second:** a script detects changes cheaply. The model reads only the changed code, then updates the page and redraws.
- **Changes land in the morning brief**, and git keeps every version.
- **Anything added to a page is added to the watch list.**
