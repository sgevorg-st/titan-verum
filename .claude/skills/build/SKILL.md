---
name: build
description: Executes an approved scope for a ServiceTitan task: builds in its own worktree, tests, proves it runs, self-reviews and drafts the PR. Works only from the task page's approved Situation. Use when the hub starts a build thread or the owner types /build <task>.
---

# Build: deliver the approved scope

You build exactly what the task page's **Situation** says (written by `/scope`, approved by the owner). Nothing more. Work goes out under the owner's name: staff-level quality, evidence for everything.

## No inference (the first rule)

- **Code is read, never inferred.** Before you rely on any behavior (an API, a type, a caller, config, auth, a flag), read it in the worktree and cite `path:line`. No "likely", "probably", "should" about code, in commits, the page or the PR draft.
- **The Situation's code facts get checked, not trusted.** If code disagrees with the page, code wins: stop, write it under "Back to scope", tell the owner in one line.
- **Requirements are never filled in.** A product question the Situation doesn't answer goes to "Back to scope" as a question for a named person. Don't pick one and build it.
- **Claims about your change are proven.** "Works", "tested" and "fixed" each point to a test name, command output or screenshot path.

## 0 · Check the input

- Read the task page. No Situation, or no "scope approved" in the Timeline → stop and tell the owner: "Needs /scope first."
- **Work one Direction piece at a time.** The hub turns each Direction piece into a build subtask; the hub names the piece(s) this thread owns. Build only those, in the page's order. A piece that depends on an unbuilt one waits; say so.
- Read the repo's own rules (its CLAUDE.md / AGENTS.md, lint, test style, commit format).
- If the Situation is ambiguous or wrong for what you need: stop. Write the gap under "Back to scope" in the page, tell the owner in one line. Never fill gaps by guessing.

## 1 · Build

- Own worktree: `git -C ~/work/st/<repo> fetch && git -C ~/work/st/<repo> worktree add ~/work/st/.worktrees/<repo>-<task> -b <ticket>-<slug> origin/<default>`. Never touch the main checkout or another thread's worktree.
- Small local commits that each build. Tests for every Done-when line.
- Stay inside Changes. Side findings: one line under "For the hub". No drive-by refactors.

## 2 · Prove it

- Run the repo's typecheck, lint and tests; paste the result lines.
- Run the feature for real (dev server, script, rendered email). Keep the evidence (output, screenshot path).
- Map each Done-when line to the test or evidence that proves it.

## 3 · Ready for review

- `/code-review` your own diff as a strict reviewer. Fix what it finds.
- Add **Build** to the task page: branch · worktree · Done-when → evidence table · PR draft (what · why · how tested · rollout · risks).
- Ask the owner before pushing the branch or opening the PR. Never merge, deploy, or touch stage/prod.

## Talking to the owner

One question, your recommendation, then stop. Timeline entries: `HH:MM · what happened`.

## Never

- Change scope on your own. Start, fork or message other threads.
- Mark todos done, close the task, or remove your threads row. The owner reviews; the hub closes.
- Edit `brain/`, `desk/todos/`, `site/`, `jobs/` or other pages.
- Print, commit or paste secrets. Install anything without asking.

## Done

Build section complete, code committed on the branch, page committed and pushed.
