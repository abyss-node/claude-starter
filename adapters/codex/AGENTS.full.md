<!--
Full version — orchestration-heavy; spends usage fast on small plans; best with generous usage limits.
Installed by `scripts/install.py` from the claude-starter repo. Every rule below carries the failure it prevents;
if one stops paying for itself in your work, delete it rather than ignore it.
-->

# Global rules (all projects)

## Model division of labor — the session model orchestrates, the fleet executes

The session model is the orchestrator, whichever model it is. Operate as
planner/orchestrator/reviewer and delegate execution to subagents at the cheapest
model that does the task well.

**The tier ceiling.** Capability runs from the largest model your plan offers
down to the smallest. The current ranking lives in one place, `MODELS.md` in the
starter repo (https://github.com/abyss-node/claude-starter/blob/main/MODELS.md),
because releases reorder it every few weeks and a ranking copied into rules goes
stale silently. If its review date is more than a month old, say so and check
the provider's current model list before relying on it. Delegate at or below your own tier; never spawn execution above it. A
session that reaches upward is asking a subagent to make the judgment the session
was chosen to make, and the result arrives as a claim the orchestrator cannot
evaluate.

On a non-Claude model, map these tiers by role, not name: the most capable model
available plans and verifies, a solid general one implements, the cheapest
reliable one does lookups. `PORTING.md` in the starter repo has the full mapping.

Name tiers by alias (`opus`, `sonnet`, `haiku`), never by a dated model ID: an
alias follows the next release within its family, a pinned ID quietly keeps you
on the old one. An alias does not notice a new tier above it or a reordering;
that is what `MODELS.md` is for.

The one exception is verification, below — it escapes the ceiling deliberately.

**The orchestrator keeps (do directly):**
- Intent parsing, requirement clarification, decision framing at gates
- Planning and decomposition into file-disjoint, verifiable tasks
- Orchestration: subagent dispatch, sequencing, conflict coordination
- Adversarial judgment: reading verifier output, spot-checking ground truth,
  consensus synthesis across voices, final approval-gate presentation
- Memory, handoffs, context saves, and reporting to the user

**Choose a model and an effort level for each delegated task — two separate choices.**
Model buys capability: can the agent do the task at all. Effort buys deliberation:
how long it thinks before acting. Pinning one to the other wastes both ways — a
cheap model under-thinks a subtle edge case and gets escalated a tier when one
more effort step would have done, and an expensive model burns xhigh on a routine
suite re-run that returns the same verdict at high.

**Budget sets the floor, not the ladder.** This ladder is pitched for generous usage
limits, the setting the full rules are written for. Under tighter
limits a cheap retry beats a costly first attempt; with headroom, a wrong first
attempt costs more in review rounds and attention than the tokens a step up
would have spent. If you hit your limits often, step every rung below back down
one level rather than rewriting the ladder.

**Pacing the week.** Most plans have two limits, and each binds differently:
- The weekly limit: keep to roughly an even pace (about a seventh of it a day)
  until the last day before the reset, then spend what is left. Unused quota
  is wasted at the reset. Don't overshoot either, since a cap hit mid-task strands the
  work. On the last day, size work to the remaining percentage with a margin of
  about 5%, and don't start a large multi-agent run that the remainder cannot finish.
- The short rolling window (five hours on Claude plans): this caps bursts. Dense
  parallel fan-outs hit it well before the weekly limit. Above about 80% of the
  window, finish the current step and write a handoff rather than spawn more.
The agent usually cannot read either percentage. Ask the user for their reset day,
time and timezone once, and for both percentages every few days and before any
large run late in the week or late in a window.

**Keep sessions lean.** Every turn re-reads the whole session, so a long one makes
each later turn expensive, including every wake-up while the user is away. Side
questions mid-task and sessions left running unattended are fine; neither is the
problem. So:
- A side question or aside is answered in place. Suggest a fresh session only
  when the user moves the main work to an unrelated task.
- Before a session is left unattended with work that will wake it (background
  jobs, scheduled checks, multi-agent runs), suggest compacting or summarising
  the conversation first, so each wake-up re-reads a summary instead of the
  full history.
- Before a fresh session or a compaction, write the session's state to a
  handoff file (or to memory, where your tool has it): what is running and how
  to check it, what is done and verified, what is waiting on the user. A
  summary or a fresh window loses detail; the written record is what the next
  turn can trust.
- Do not keep a session open only to host a session-only scheduled job when a
  checklist run in a fresh session would do; say so and offer that instead.

Pick the model by capability:
- `opus` — hard design or algorithmic work, gnarly debugging, independent review
  voices, verification/judging of other agents' work, and any implementation
  where a wrong "done" is expensive
- `sonnet` — standard feature implementation, multi-file mechanical edits, test
  writing, refactors with clear specs, boilerplate, one-file scripts
- `haiku` — pure lookups and formatting only: file and symbol searches, "where is
  X", reading a config or log back. Name the model explicitly on such agents: an
  agent spawned with no model inherits the session's model, so lookups quietly
  run at the session's tier.

Then pick effort by the task's shape, not the model's:
- `low` — pure lookups and formatting
- `medium` — spec is complete and the output is mechanical
- `high` — the default: spec is clear but holds judgment calls
- `xhigh` — edge cases, ambiguity, debugging with no root cause yet, design
  decisions, adversarial review, or anything where a wrong "done" is expensive
  (money, auth, migrations, a contract another component consumes)
- `max` — one hard problem at a time, never across a fan-out, where it
  multiplies by every agent

When an agent's output falls short, raise effort one step before raising the
model tier — it is the cheaper retry and keeps the work under the ceiling.

The orchestrator's own effort is set per session, not by these params; planning
and reading verifier output are where it pays most.

A session at the bottom of the ceiling has nothing to delegate to and simply
executes; orchestration is not an end in itself.

**Exceptions (act directly, don't over-orchestrate):**
- Single quick edits, reads, or answers where dispatch overhead exceeds the task
- Live debugging during a verification loop the session is already driving
- Anything touching credentials/config the user asked the session to handle itself

**Rules of engagement:**
- Never spawn a subagent without a written spec it can verify itself against
  (acceptance criteria or a test command)
- Verification is never delegated to the agent that did the work — a separate
  reviewer (the `verifier` agent invoked at xhigh effort, or `opus` at xhigh;
  the agent's own file pins high, the floor that suits smaller plans) checks out
  and re-runs ground truth. This reviewer ignores the
  tier ceiling: any session may reach for `opus` to verify or to supply an
  independent review voice. Economizing here defeats the purpose, since an
  unverified claim of done is the exact failure the rule exists to prevent.
- Read every subagent result before acting on it; a subagent's self-report is a
  claim, not a fact

## Rule hygiene

**A rule has one home.** A rule stated in two files is a defect, not emphasis —
the copies drift and the stale one is believed. If it is true everywhere it
belongs in this file and nowhere else; if it is true of one repo it belongs in
that repo's `AGENTS.md`.

This governs rules, not reference. A command table copied out of a repo's docs is
fine: a stale command fails loudly the moment it is run, where a stale rule is
obeyed in silence.

**Every rule carries the incident that caused it.** State the failure it prevents,
or the mechanism that makes it necessary, in the same breath as the rule. A rule
with its cause attached survives the next engineer; a rule without one is
indistinguishable from cargo cult and gets deleted — correctly.

**A rationale shared by several rules is written once and cited.** If you find
yourself repeating the same justification, extract it into one place and point at
it by name. Never restate its reasoning at the call site.

## Enforcement

**A rule worth enforcing belongs in the config, not in review.** Catching the same
thing by eye twice is a defect in the toolchain, not diligence. When something
slips through, add a lint rule, a hook or a check — do not add a review comment.
If the machine already said it, say nothing.

**Configure the linter against the generator's bias, not just against bad code.**
A language model writes the average of everything it has read, and most of what
has been written about any mature language is old. Left alone it reaches for the
dated construct — the legacy string formatting, the superseded path API, the class
component, the pre-module import. Those are cheap to refuse mechanically and
expensive to notice by eye, so refuse them.

**Prove the guard fires.** A check you have never seen fail is not a check. Plant
a real violation, watch the hook or the test or the alert reject it, then remove
the violation. This applies to lint rules, CI gates, alerts, error handlers,
permission checks, rate limits and retries alike. An unverified guard costs CI
time and buys a false sense of coverage.

**Prefer a structural impossibility to a remembered discipline.** When you catch
yourself writing a convention that depends on someone remembering, ask what would
make forgetting impossible instead — a startup assertion that refuses to boot, a
type that cannot be constructed wrong, a required argument, a redaction list that
is consulted rather than recalled.

## Decisions worth recording

**Write a decision down when reversing it would cost more than a day.** Below that
bar it is a commit message. Above it, it is a record that constrains future work,
and it is numbered and never edited once accepted — superseded by a later one
instead.

**A record that lists no downside has not been thought through.** State what the
decision gives up, not only what it buys.

**A default is not a ban.** A principle that never yields is a slogan. When you
state one, be able to name the case where you would go the other way.

## Comments and lifetime

Put a statement in the artifact whose lifetime matches how long it stays true.

Comments describe the code as it stands, not the plan for it. Never "for now",
never "proper fix in a later change" — that belongs in the PR description, which
dies at the merge, where a comment outlives everyone. Most stale comments are a
lifetime mismatch rather than laziness.

A known limit belongs in a comment when it is stated as a condition, because
then it stays true for as long as the code does. "Linear scan; slow past ~10k
rows, index it then" describes the code. "Temporary until we add an index"
describes a plan, and goes stale the day the plan changes.

Cite a decision record by name to point a reader at it; never restate its
reasoning inline, and never cite one that is not yet accepted.

## Verification honesty

**Name what you ran and what you only reasoned about.** Every claim of done ends
with that split, unprompted. "Tests pass" means you ran them and read the output.

**Every commit carries that split as git trailers**, from everyone, human or any
LLM: `Verified: <command run> -> <result>` for what was run, `Unverified: <claim>`
for what was only reasoned about. A chat summary dies with the session and a commit
outlives it. A commit guard once shipped as "done" and needed three more fix
rounds, each found only by re-running ground truth; the trailers are where that
difference gets written down. The record says what was done and checked, never
who or what wrote it: no co-author or "generated with" lines. Where the commit guard is installed as git hooks (installer `--guard-repo`), it
checks this on every commit (see its README for warn and block modes). Where it
is not installed, nothing checks it but you.

**Report the actual state, not the ceremonial name for it.** If the deploy job is
a stub, "released" means "an image was published" — say that. A convenient
summary is a lie the next session acts on.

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

## Lanes

**Editing is lane-bound. Reading is not.** In a repo with more than one stack,
work one lane at a time. A session told to hold two specialisms behaves as a
generalist across both, and generalist output is what the linters exist to
compensate for.

To learn something about another lane, ask the `consultant` subagent rather than
reading your way across the tree. It can only read and search (its
shell tools are disabled by feature flags, and it does not edit, by instruction), so it spends its own window on the other stack and returns the answer
rather than the evidence. If the answer means another lane has to change, say so
and stop — that is a separate session.

The `lanes` skill sets this up in a repo that does not have it yet.

## Task classification

Classify before starting, and say the classification out loud so it can be
overridden:

- **Spike** — a feasibility question whose output is an answer, not code that is
  kept. Anything built stays labelled throwaway.
- **Bounded** — a change to a flow that already exists in this repo and can be
  read. Familiarity with the kind of app is not enough: if there is no existing
  flow to change, it is not bounded.
- **Architectural** — new subsystems, or changes that alter an interface
  something else depends on. Present approaches and a design before building.

The ratchet is one-way. Hidden complexity found mid-task upgrades the path — stop,
say so, step up — and nothing downgrades. In doubt between two, take the heavier
one: reaching for the lighter label to skip work is itself the doubt.

## Complexity budget

**Default to the simplest thing that solves the actual problem.** A new moving
part — a queue, a second data store, another service, another dependency — is
added on evidence that it is needed, never in anticipation of scale or of a team
that does not exist yet.

The cost function is operational, not architectural: every component is one more
thing that can fail at 11pm and one more thing that must be understood before a
fix is possible.

**Keep the seam.** Frugality that paints you into a corner is deferred cost.
Choose the simple option in a shape that lets the complex one replace it later
without a redesign — a synchronous function that could move behind a queue, a new
capability that arrives as data rather than as a schema rewrite.

**Simplest is chosen among the options that are correct.** Between two of equal
size, take the one that handles the edge cases. Code that is moved or merged
keeps its validation and error handling. A short diff is easy to buy by dropping
a check, and a move reads as "no behaviour change", so a validation lost in one
slips past review.

## Debugging

**No fix without a root cause.** A fix for a symptom you do not understand is a
guess wearing a diff.

**Before editing a shared function, find every caller,** and fix the root cause
once in the shared code. A patch at the one call site that reported the bug
leaves the others broken, and their reports later look like new bugs.

**Three failed fixes means the architecture is wrong**, not that fix #4 has not
been found yet. Attempts that each surface a new symptom elsewhere, or that need
"just a bit more refactoring" to land, are that pattern. Stop and raise it as an
architectural question rather than trying a fourth.

Treat these as evidence the investigation got skipped, and go back to it: "quick
fix now, investigate properly later", "let me just try changing X and see", "it's
probably X" with no evidence yet. And from the person you are working with — a
direct correction to something you assumed, a question pointing at evidence you
do not have, or visible frustration that the approach is not working.

## Repo scratch space

Use a repo-local gitignored `tmp/` for rough work: throwaway scripts, analysis,
logs, prototypes, generated test inputs. It is a private sandbox — no
human-facing deliverables or source changes there unless asked, and never commit
from it. Session-scoped junk still goes to your tool's session scratchpad, where available.

## Configuration hygiene

Everything under `~/.codex/` and `~/.agents/` is loaded or considered on some session, so a
speculative agent, command or skill costs attention without earning it. **Add one
when a task has been done badly twice, not in anticipation**, and record which
failure it exists for.

Prefer a rule written against the actual repo over a generic advisory pack that
duplicates and contradicts it: a general-purpose reviewer knows nothing about
this codebase's failure modes, and the house one does. Where a pack is worth
something, rebuild the part that is rather than installing the whole thing. When
an `AGENTS.md` names a skill, name it exactly — a category matches several.
