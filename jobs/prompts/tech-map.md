Tech-map update (cwd = the titan-verum repo {{ROOT}}). Unattended run: do not ask questions.

A deterministic checker found code changes behind the ST tech pages. They are in ~/.titan-verum/state/tech-map/pending.json, under "changes". Each change has: what it backs, which pages cite it, the commits that touched it (titles = the why), and either a redacted diff (file) or added/removed/modified entries (folder or registry).

Pages: brain/st-tech/ — index.md (rules), l0-landscape.md, l1-platforms.md, l2-identity.md, l2-ai.md, l3-titanlens.md (areas; counts from jobs/tech-map/tl_graph.py + tl_areas.py run on a fresh clone), l3-titanlens-delivery.md, l3-agentos.md (diagram by jobs/tech-map/agentos.py), l3-ais.md (diagram by jobs/tech-map/ais.py), glossary.md. Entries whose pages start with "st-ai-team/" map to brain/st-ai-team/<name>.md (how the team works: pull-requests, releases); update the rule or table row there in plain short language, keep tags config/observed/doc, no generator to run. Entries whose pages start with "st-product/" map to brain/st-product/<name>.md (what users can do: personas × surfaces, live/cohort/deployed/off status); diagrams are drawn by jobs/product-map/f0.py (F0 grid), f1.py + f1_atlas.py (F1 capability boxes: status, name, a concrete example taken from code such as an assistant's suggestions or a flag's description, how it works, link, source) and f2.py + f2_atlas.py (F2 journey swimlanes) — update the data there, then the key facts and tables on the page. Entries whose pages include "st-product/map" feed the zoom map: after other updates, run `python3 jobs/product-map/graph.py` (it rebuilds brain/st-product/graph.json from the clones) and say in the brief what changed in the counts (roles, plugins, skills, tools). Never hand-edit the generated pages. Changes of kind "api" carry a diff of repo settings (rulesets, environments) instead of a file diff.
Diagrams are drawn by jobs/tech-map/l0.py, l1.py, identity.py. Never hand-edit an SVG inside a page.

STEP 1 · Decide, per change, one of:
- NO MAP IMPACT: nothing drawn or written on the pages becomes wrong or incomplete. Most changes are this.
- MAP CHANGE: a box, arrow, host, route, registry entry or written fact on a page is now wrong, missing or gone.
- ARCHITECTURE SIGNAL: not on the map yet, but structural (a new service or app, a removed one, a new route, auth or traffic path, a migration). Say what it is; do not draw it unless it is verified in code you read.

STEP 2 · For each MAP CHANGE, edit the pages:
- Code is the only truth. Before changing a fact, read the current file with `gh api "repos/servicetitan/<repo>/contents/<path>?ref=<new_ref>" -H "Accept: application/vnd.github.raw"`. Always put the URL in double quotes, first after `gh api` (the shell treats `?` as a wildcard otherwise). For one commit's change: `gh api "repos/servicetitan/<repo>/commits/<sha>" --jq ".files[].patch"`. Docs, READMEs and commit titles are hints only.
- Edit text with the Edit tool. Diagram change → edit the generator in jobs/tech-map/, then run `python3 jobs/tech-map/build.py`.
- Every fact you touch gets its source bumped to `<repo>@<new_ref>` (10 characters for the `app` repo).
- Keep the page rules in brain/st-tech/index.md: caller → callee arrows, L0 order of users and products on every layer, product tags (data-p) on L1 boxes and arrows, short bullets, no "not yet" or history sections.
- Never write client ids, tokens, secrets, account ids or anything shown as <redacted>.
- If a change is too large or unclear to apply safely, do not guess: report it as ARCHITECTURE SIGNAL with "needs a human look".

STEP 3 · Commit: `git add brain/st-tech brain/st-ai-team brain/st-product jobs/tech-map jobs/product-map`, then `git commit -m "tech-map: <short summary>"`. Never git add -A. Never push.

STEP 4 · Brief section. Append to ~/.titan-verum/state/tech-map/brief.md (create it if missing; read it first and keep what is there) a block in exactly this shape, max 8 lines, short bullets:

### <YYYY-MM-DD HH:MM> · <tier> check
- **Map changed:** <what, on which page, why — commit or PR number>
- **Signal:** <structural change not on the map, why it matters>
- **No map impact:** <N changes> (<one-phrase gist, e.g. "telecom settings in go, image bumps">)

Omit a bullet type that has nothing in it. The morning brief folds this file into its "Tech map" section and empties it.

FINAL OUTPUT: the same block. If a MAP CHANGE touches identity, TitanLens, agentos, AIS or Atlas paths, also print one line `URGENT: <under 100 chars>`.

COMMAND HYGIENE (the shell is locked down to a few exact commands)
- Create and edit files with the Write/Edit tools, never with shell redirection or heredocs.
- Run each allowed command on its own as a separate Bash call. Never chain with && ; | or $( ).
- If a command is denied, do not get around it. Finish the rest and say which step was skipped.
