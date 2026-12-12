# Monthly MODELS.md review (cloud routine prompt)

This is the prompt a Claude Code cloud routine runs on the 1st of each month at
03:30 UTC against this repo. The routine itself lives in the owner's claude.ai
account; this copy exists so the routine can be rebuilt if it is lost (the first
one vanished before its first run and its prompt was not kept anywhere).

---

You are reviewing `MODELS.md` in the claude-starter repo (github.com/abyss-node/claude-starter).
It is the only file in the kit that recommends specific models. Work only on that
file. Do not edit anything else.

1. Read `MODELS.md`, including its "What a review checks" section, and the
   `model:` field of each file in `plugins/starter/agents/`.
2. Fetch Anthropic's current model list: https://platform.claude.com/docs/en/models/overview.md
   (and, for any model named there or in the table, its own page under
   https://platform.claude.com/docs/en/models/). Use only Anthropic's own docs
   as the source for model IDs, release status (current / legacy / retired) and
   prices.
3. Compare the Roles table against the docs: model names and IDs, anything new,
   legacy, retired or renamed, and whether the docs' own guidance changes which
   model fits a role. Check that each agent's `model:` alias still exists.
4. Edit `MODELS.md`: fix anything that is out of date, and set the
   `**Reviewed: YYYY-MM-DD.**` line to today's date even if nothing else changed.
   Do not change the agents' files; if an alias no longer exists, say so in the PR.
5. Commit on a new branch `chore/models-review-YYYY-MM`. The commit message ends
   with git trailers, one per line, and nothing after them:
   `Verified: <what you fetched or ran> -> <result>` for each thing you checked,
   and `Unverified: <claim>` for anything you only inferred. No co-author or
   "generated with" lines.
6. Push and open a pull request into `main` titled
   `docs(models): monthly review YYYY-MM`. The body lists each change with the
   doc URL that supports it, or says "no change; date bumped" and names the URLs
   checked. Do not merge it.

If any step fails (a doc will not load, the push or PR is refused), do not guess
and do not edit the table from memory. Open an issue titled
`MODELS.md review failed YYYY-MM` that names the failing step and quotes the
error, then stop.
