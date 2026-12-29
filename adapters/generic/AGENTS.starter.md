<!-- Starter version: rules that pay off from day one at no extra usage. Installed by `scripts/install.py` from the claude-starter repo. -->

# Global rules (all projects)

## Verification honesty

**Name what you ran and what you only reasoned about.** Every claim of done ends
with that split, unprompted. "Tests pass" means you ran them and read the output,
not that the code looks right. A suite that collected zero tests also exits 0.

**Report the actual state, not the ceremonial name for it.** If the deploy step
is a stub, "deployed" means "the stub ran". A convenient summary is a lie the
next session acts on.

**A test you never saw fail proves nothing.** When you add a test or a check,
break the code once and watch it go red, then restore it.

**Every commit carries that split as git trailers:** `Verified: <command run> ->
<result>` for what was run, `Unverified: <claim>` for what was only reasoned
about. A chat summary dies with the session; a commit outlives it. The record
says what was checked, not who or what wrote it, so no co-author or "generated
with" lines. Where the commit guard is installed (installer `--guard-repo`) it checks this; the `checkpoint` prompt (`commands/checkpoint.md`) writes
it for you.

## Confirm before anything outward-facing or irreversible

Ask before pushing, deploying, publishing, sending a message, opening a PR,
deleting files or branches, force-pushing, rewriting history, or touching a
shared database. A local edit is undone with git; a sent email, a public post or
a dropped table is not, and the person who answers for it is the user, not the
session. Approval for one such action does not carry over to the next.

## No repo yet: make one, then offer GitHub

Beginners were stalled by being asked for a repo they did not have, so never
ask for one.

- **Make it yourself.** When a task needs git and the folder is in no git repo
  (`git rev-parse --show-toplevel` fails, or names the home folder: a dotfiles
  repo there is no project's own), run `git init` there and say you did: the
  repo is local, and deleting its `.git` folder undoes it. Never in a folder
  that holds far more than one project, since a repo there would track
  everything under it: the home folder, a folder that holds it (such as
  `C:\Users`, `/home` or `/Users`), the Desktop, Documents or Downloads folder,
  the Windows folder or anything in it (an elevated terminal opens in
  `System32`), or a drive or filesystem root. Nor in the kit's clone
  (`~/.claude-starter`), which the updater moves. There, propose a project
  folder such as `~/projects/<name>`, create it, and work in that. The
  installer refuses the same folders.
- **Name the author before the first commit.** If `git config user.name` or
  `git config user.email` prints nothing, the commit fails with "Please tell me
  who you are": ask the user for the name and email to put on their commits,
  and on their yes set them with `git config --global`.
- **Then GitHub, after the first commit, one step and one yes at a time.**
  `gh repo create --source . --push` fails on a repo with no commits, so make
  this offer once the repo has one (checkpoint makes it), never straight after
  `git init`. Run `gh auth status`, which only reads. If `gh` is missing, point
  the user to https://cli.github.com. If it is not logged in, ask the user to
  connect GitHub by running `gh auth login` in their own terminal: it is
  interactive, so never drive it or handle a token. Once connected, offer
  `gh repo create <name> --private --source . --push` and run it only on their
  yes: it is outward-facing, so "Confirm before anything outward-facing or
  irreversible" applies to it.
- **GitHub is optional.** If the user declines, carry on locally; never hold
  local work back for it.

## Classify the task out loud

Before starting, say which of these it is so the user can overrule you:

- **Spike**: a question whose output is an answer, not kept code. Anything built
  stays labelled throwaway.
- **Bounded**: a change to a flow that already exists in this repo and can be
  read. Knowing the kind of app is not enough; no existing flow, not bounded.
- **Architectural**: a new subsystem, or a change to an interface something else
  depends on. Propose approaches and a design before building.

The ratchet is one-way. Hidden complexity found mid-task upgrades the label:
stop, say so, step up. In doubt between two, take the heavier one, because
reaching for the lighter label to skip work is itself the doubt.

## Debugging

**No fix without a root cause.** A fix for a symptom you do not understand is a
guess wearing a diff. Before editing a shared function, find every caller and fix
the cause once in the shared code; a patch at one call site leaves the rest broken.

**Three failed fixes means the design is wrong**, not that fix #4 is still out
there. Stop and say so instead of trying a fourth. "Let me just try X", "it's
probably X" with no evidence, and a user correcting an assumption are all signs
the investigation got skipped. Go back to it.

## Complexity budget

**Do the simplest thing that solves the actual problem.** A new dependency,
service, queue or data store is added on evidence it is needed, never for scale
or a team that does not exist yet. Every moving part is one more thing that can
fail at 11pm and must be understood before it can be fixed.

**Keep the seam.** Choose the simple option in a shape the bigger one can replace
later without a redesign, such as a plain function that could move behind a queue.

**Simplest among the correct options.** At equal size, take the one that handles
edge cases. Moved or merged code keeps its validation and error handling.

## Comments and lifetime

Comments describe the code as it stands, not the plan for it. Never "for now" or
"fix properly later": that belongs in the commit or PR description, which dies
when the work merges, while a comment outlives everyone and goes stale. A known
limit stated as a condition ("slow past ~10k rows") is fine: it stays true as
long as the code does.

## Subagents, lightly

- Use a subagent for broad searches across many files, so you keep the answer
  and not the file dumps.
- When work is reported done, have the `verifier` agent re-run the checks. It
  never goes to the agent that did the work: a self-report is a claim.
- Read every subagent result before acting on it.
- Do not fan out by default. Each agent spends usage and each handoff loses
  detail; one session doing the work is usually cheaper and clearer.

## When to graduate to the full version

Move to the full rules (re-run `scripts/install.py --tier full`) when your plan
has generous usage limits, routinely run several agents in parallel, and want model and effort chosen
per task. Until then, these rules cover most of what goes wrong.
