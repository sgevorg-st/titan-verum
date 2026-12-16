# Pull requests

Up: [How the team works](#/brain/st-ai-team/index)

## Both repos

1. Branch from `master`.
2. Title: conventional commit, e.g. `feat(delivery): …`, plus the SKY key.
3. Open the PR ready, not draft; bot reviewers skip drafts.
4. Fix the bot comments (Cursor, Claude, Codex) before asking a person.
5. Post in #agentos-core-team: link, one line, SKY key, @reviewer. For stacked PRs, give the order.
6. Merge soon after approval. Reactions: 👀 looking, ✅ done.

## Per repo

| | titan-lens | agentos |
|---|---|---|
| Approvals needed | none (code owner only on release files) | 1, from `skynet-platform` |
| Checks that block merge | none enforced | PR title, tests |
| How it merges | merge queue, squash | squash, auto-merge |
| Who usually reviews | Cursor bots | Claude bot, then Mehmet, Armen or Paul |
| Typical time to merge | ~2 hours | ~15 hours |

Sources: titan-lens@3f06ab1 `.github/CODEOWNERS`; agentos@68e5de7 `.github/CODEOWNERS`, `.github/pr-title-checker-config.json`; repo rulesets; last 60 merged PRs each.

## titan-lens extras

From titan-lens@3f06ab1 `AGENTS.md`:
- PR body opens with a 1–2 sentence summary in bold, then `## Summary`.
- Database migrations only add; anything else needs the `migration-contract` label.
- Test fixtures must match what the app writes today.

## agentos extras

- Run the pre-commit hook (ruff, dotnet format).
