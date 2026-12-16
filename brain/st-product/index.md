# ST product: what users can do, and what serves it

The capability side of the [tech map](#/brain/st-tech/index). Same rules, other axis: tech pages say how things are built, product pages say what people can do with them. Every capability links to the tech that serves it.

## Pages

- [Map](#/brain/st-product/map): zoom from product to persona, assistant, plugin, skill and tool. Every box shows what it does, an example, and what it runs on. Built from code by `jobs/product-map/graph.py`.

- [F0 · Experiences](#/brain/st-product/f0-experiences): each persona × surface, what is live today (Atlas + TitanLens).
- F1 · Capabilities: Atlas, two faces of the same boxes: [by part](#/brain/st-product/f1-atlas) (how it's built) · [by persona](#/brain/st-product/f1-atlas-by-persona) (who gets what) · [TitanLens](#/brain/st-product/f1-titanlens) · [Max agents](#/brain/st-product/f1-max)\* (each agent Ara names, its code, owner and scorecard; \*the agent list is still being defined, may change)
- F2 · Journeys: [ask Atlas a question](#/brain/st-product/f2-atlas-ask) · [TitanLens scheduled email](#/brain/st-product/f2-titanlens-email)

## Layers

| Layer | Question it answers | Links to |
|---|---|---|
| F0 · Experiences | who can do what, on which surface | F1 capabilities |
| F1 · Capabilities | what one product's features are, and their status | the tech boxes that serve each one |
| F2 · Journeys | one thing a person does, step by step, and which system does each step | tech L2/L3 boxes and flows (no redraw of internals) |

## Rules

- **Now = prod only.** A capability is "live" only if code turns it on in prod: registry `environments.prod`, Platz prod stamps, gates and flags.
- **Status is one of:** live · cohort (behind a LaunchDarkly or platform flag) · per org/tenant (an org setting or paid-module gate; prod state is in a database, not code) · deployed (running in prod, who reaches it not traced) · off in prod.
- **Every capability cell links to tech.** Click goes to the L2/L3 page that serves it; hover shows the `repo@commit` source.
- **Target is a separate view.** Requirements (e.g. Multi-Agent, `OR-9`) are overlaid with their ID and marked exists · partial · missing. Never mixed into Now.
- **Order matches tech L0:** personas and products keep the same left-to-right order on every page.
- **Opinions live elsewhere.** Who thinks what, and where we could push, goes on a team page, not on the map.
