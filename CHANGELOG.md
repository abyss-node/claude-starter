# Changelog

Notable changes to claude-starter, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/). The version lives in `kit.json`;
`plugin.json` and `marketplace.json` must match it, and a test checks that.

Every migration a release ships is listed under it by ID, so `starter-update`
can show what each one does before it runs.

## [0.10.0] - 2026-12-29

### Added

- Three rules in both tiers. Debugging: before editing a shared function, find
  every caller and fix the root cause once in the shared code. Complexity
  budget: the simplest option is chosen among the correct ones, and moved or
  merged code keeps its validation and error handling. Comments and lifetime: a
  known limit stated as a condition ("slow past ~10k rows") is a fine comment,
  where a plan ("temporary until...") is not.

### Changed

- `MODELS.md` review of 2026-12-27: the Upper role resolves to Opus 5.6
  (`claude-opus-5-6`) and the Middle role to Sonnet 5.6 (`claude-sonnet-5-6`).
  Fable 5.2 and Haiku 5.5 are unchanged. The Top role's Claude Code alias is
  now `fable`, and `opus` and `sonnet` reach the 5.6 models from Claude Code
  v2.1.354. The agents use only the `opus` and `sonnet` aliases, which still exist.

## [0.9.1] - 2026-12-07

### Fixed

- The commit guard's record check now finds a trailer exactly where git does
  (`git log --format=%(trailers)`, git's `trailer.c`). It took a last paragraph
  as a trailer block when a quarter of its lines were trailers, so prose ending
  in a `Verified:` line passed, though git reads no trailer there: git needs
  every line to be a trailer, or a `Signed-off-by:` or `(cherry picked from
  commit` line and at least a quarter trailers. The same rewrite fixes the
  other places the two disagreed: `git commit -v` (the diff below the scissors
  line was read as the last paragraph, so a correct record was blocked), a
  record folded onto a continuation line, `Verified :` and `VERIFIED:`, an
  indented line above the trailers, a comment line between prose and the
  record, an old-style `Conflicts:` block, keys that start with a digit or
  have an empty value, and a form feed or Unicode line separator, which the
  guard split lines on and git does not. The commit-msg hook now reads its
  file as bytes, so a `git commit -v` file an editor saved with CR LF is
  judged as upstream git stores it (diff and all), not cut at the scissors
  line. A new test runs
  `git interpret-trailers --parse --no-divider` on 46 written cases and 300
  generated ones and requires the guard's answer to match git's on each. The
  commit-guard dojo's held-out checks carried a copy of the same rule and get
  the same fix, with a test that keeps the two copies in step.
- A message whose last line has no newline is read as git reads it. git ends
  such a line before reading trailers, so a message ending in an unterminated
  `Conflicts:` line has that line dropped as an old-style conflicts block, and
  the record above it counts. The guard read the bytes as given and blocked
  it. Pre-push still reads a stored commit's bytes as they are, as
  `git log --format=%(trailers)` does: only `git commit --cleanup=verbatim`
  stores an unterminated message, and git then reads no record there.
- Leading blank lines no longer hide a missing record. `git commit` drops them,
  and `git log --format=%(trailers)` skips them even in a commit stored with
  `--cleanup=verbatim`, so in a message of two blank lines and then
  `Verified: pytest -> ok` the record is the subject line and the commit has no
  trailer. The commit-msg hook, judging the
  raw file, passed it, and pre-push passed the verbatim-stored commit. Both
  now drop leading blank lines first.

### Known limits of the record check

- **A CR LF scissors line.** Git for Windows (2.54) cuts a `git commit -v`
  message at a scissors line ending in CR LF; upstream git (2.53 on Linux) does
  not. The guard follows upstream. So under Git for Windows, if an editor saves
  the `git commit -v` file with CR LF, the commit-msg hook can block a message
  git stores with a record, or pass one whose record sits below the scissors
  line, which git drops from the stored message.
- **A `trailer.separators` setting without `:`.** The guard does not read git
  config. With, say, `trailer.separators` set to `=`, git reads no
  `Verified:` line as a trailer and shows the commit without a record, while
  the guard still passes it. The default separator `:` is unaffected.
- **The rest of `git commit`'s cleanup.** The commit-msg hook drops leading
  blank lines and ends the last line, as git does, but cannot tell how the
  commit was started, so it keeps comment lines (git drops them only in the
  editor flow) and trailing whitespace (git strips it, but in a
  `git commit -v` file only after cutting at the scissors line). So a message
  such as `# note`, a blank line, then the record passes the hook, while the
  editor flow stores the record as the subject line; and a scissors line typed
  with a trailing space into a `-m` or `-F` message is not a cut to the hook
  but is one in the stored commit. Pre-push reads the stored commit and flags
  what the hook passed.

## [0.9.0] - 2026-11-22

### Added

- A "Keep sessions lean" rule in the full rules, after "Pacing the week". Every
  turn re-reads the whole session, so a long one makes each later turn costly,
  and every wake-up while the user is away. It says to answer a side question
  in place and suggest `/clear` only when the main work moves to an unrelated
  task, to suggest `/compact` before a session is left unattended with work
  that will wake it, to write the session's state to a handoff file (or to
  memory, where the tool has it) before either, and not to hold a session open
  only for a session-only scheduled job. Claude Code's copy names `/clear` and
  `/compact`; the other tools' copies say "a fresh session" and "compacting
  or summarising the conversation", since the kit has not checked those commands
  in any other tool. The light rules do not get it: they have no pacing rule
  for it to follow, and the full tier is where unattended multi-agent runs
  live.
- `core/terms.json` guards `/clear` and `/compact` as Claude Code's own, with
  or without backticks, so a build for another tool that names either now
  fails with its file and line. Two lines of OpenCode's onboarding that
  already name `/compact` are allowed for that command only: OpenCode's TUI
  docs list no `/compact`, just a `session.compact` keybind, so whether those
  lines are right is still open.

### Changed

- The `haiku` row of the full rules now says what a lookup is (file and symbol
  searches, "where is X", reading a config or log back) and to name the model
  on such an agent: an agent spawned with no model inherits the session's, so
  lookups quietly ran at the top tier. The kit's own agents already pin
  `model:` in their frontmatter and are unchanged.

## [0.8.1] - 2026-11-22

### Fixed

- The lanes demo's checks no longer fail at random on Linux. Each backend they
  start took its port from listening on port 0 and closing, and Linux could
  hand that just-closed port to two starts at once; the start whose backend
  lost the bind then had its health check answered by the other backend, and
  failed with `probe-N: not a skeleton trail`, `fetch failed` or `backend
  exited with 1 before answering` (CI's `demo-mutants` job, now and then).
  Each start now claims a port in 20000-25999, below every OS's range for
  port 0, for its backend's whole life, with a listening socket on a lock port
  that the OS closes if the process dies, so no other start, in any process,
  can be handed it. A port another program already answers on is skipped,
  including one listening on 0.0.0.0 or `[::]`, which Windows lets a
  127.0.0.1 listen sit beside. A free-looking port can still be one the
  backend cannot bind: a server without `SO_REUSEADDR`
  (`socketserver.TCPServer`) failed with `[Errno 98] Address already in use`
  on a port the previous backend had just left in `TIME_WAIT`, which Node's
  own look at the port cannot see on Linux. A backend that exits before
  answering because its port is taken or refused is now started again on a
  fresh port, up to 5 times, and fails with its own output if every one is.
  A backend that exits before answering for any other reason fails its start
  at once, with its output, and is not started again. An answer counts only
  while the backend is running.

## [0.8.0] - 2026-11-22

### Added

- Three more demos, all Node and browser:
  - Synesthesia (`synesthesia`, medium): live visuals that follow sound, with a
    photosensitivity limiter on by default and a first-run warning. Analysis,
    onset, tempo, limiter and synth modules run with no browser.
  - Monster Tamer Lite (`monster-tamer-lite`, large): a small turn-based
    creature battler with a tiny overworld and a catch-and-level loop, a
    two-player mode with hidden picks on one screen, and a solo mode against a
    computer opponent.
  - Pocket Region (`pocket-region`, large): a small top-down role-playing game
    engine with tile maps, warps, a gated door, dialogue trees, a turn-based
    battle, an inventory, canonical-JSON save and load, and two scripted
    playthroughs.

### Changed

- A demo scenario's process now freezes the JavaScript built-ins, the few Node
  globals the kit uses there and what the kit's modules there export, before
  any workspace module loads, and takes the clocks away itself: a scenario is
  given `{ load, withoutClocks }`, and assigning to `Math.random` there throws.
  A verifier's workspace had hidden real bugs from Monster Tamer Lite's checks
  by changing `Number.prototype.toFixed`, `Object.getPrototypeOf` or
  `Math.random`, and another by rewriting a scenario's table of seeds; each now
  throws as the module loads, or changes nothing when the throw is caught.
- The probe's answer line carries a key the workspace's code is not given, so
  a line that code prints is not taken for the probe's. The probe writes it
  with functions it holds in constants of its own, and `node:module`'s
  `syncBuiltinESMExports` throws in its processes: a planted workspace had
  swapped `node:fs`'s `writeSync`, re-pointed the probe's named import of it,
  and rewritten the line it was then handed, key and all, so that Fair Share
  and Monster Tamer Lite passed with a planted bug.
- The probe's answer holds copies (`structuredClone`) of what each call or
  scenario returned. A typed array of the workspace's own class had given the
  serializer one length to write and bytes of another, which were read back as
  the rest of a scenario's record. A `Buffer` a call returns now arrives as a
  `Uint8Array`.
- A scenario's modules may not import a `node:` module: `scenario()` refuses
  one before any process starts. Its functions read settings the workspace's
  code beside it can change (`util.inspect.defaultOptions`). No shipped
  scenario imported one.
- In the probe's processes, all of `node:v8` but its serializer and its
  statistics, and `node:async_hooks`' `createHook` and
  `executionAsyncResource`, throw. A planted workspace had read the answer
  key from a heap snapshot and had its own answer line believed, and another
  had rewritten a scenario's record through a promise hook; Node's permission
  model allows both.
- Monster Tamer Lite's scenarios return the draws and copies themselves; its
  tests format and classify them.

### Fixed

- Held-out checks in the three new demos that rejected legal solutions now
  accept them. The verifier found these by writing legal variants of each
  reference; each is kept in the demo's `accept/mutants/legal/` list so it
  cannot return.
- A workspace module that the permission model kept from loading in a
  scenario now says so, and names the flag, on Node 22.13 too: a scenario's
  `load` rejects with the probe's own description of the refusal, where
  Pocket Region's and Monster Tamer Lite's layout checks had reported only
  22.13's "Access to this API has been restricted".
- `demos/tests` pass from a folder whose path names a tool: the two-way term
  check on `demo start` and `demo pick` output flagged the word in the paths
  they print (pytest's temp folder under `Temp\claude\`, or a clone there), and
  now reads that output with the machine's paths masked.

## [0.7.0] - 2026-11-22

### Added

- Six more demos, so `demo pick` offers every size and both languages:
  - Next Word (`next-word`, small, browser): a tiny n-gram language model,
    with bars for the next word and temperature, top-k, top-p and seed
    controls.
  - Spin Clash (`spin-clash`, medium, browser): two spinning tops in a bowl,
    steered from the keyboard, with a solo mode against a computer opponent.
  - Fever Loops (`trippy-video`, medium, Python): a seeded, looping
    maths-animation generator that writes PNG frames in plain Python.
  - Split-screen racer (`split-screen-racer`, large, browser): a two-player
    top-down racer, a car and a bike, on a hand-made track and seeded ones,
    with a deterministic simulation.
  - Commit-guard dojo (`commit-guard-dojo`, teaching, Python): three small
    commits that must get past the commit guard, graded on the record each one
    leaves in the git history.
  - Two lanes, two sessions (`lanes`, teaching, a browser frontend and a Python
    backend): one change per lane, one session each, kept apart by the lane
    rules.
- Python and mixed demos. `demo.json` gains `runtime` (`node`, `python` or
  `mixed`): a Python demo's held-out checks are a runner of its own, built on
  `demos/acceptkit.py` and started isolated on the Python that runs the
  launcher, and its workspace has no `package.json`, since its rules file
  names the launcher's `demo check`. A demo can also be graded on its git
  history (`copy_git`, with a `fixture` that builds the finished repo), take
  one kickoff per session, ship a `package.json` that `demo start` keeps, and
  ship a rules file per lane, renamed to the tool's name for one. What the
  skeleton's `.gitignore` ignores (a renderer's frames) is the program's
  output, which the no-binary-assets rule leaves alone.
- `probe.mjs` gains `scenario()`, for a check that needs more than calls with
  plain arguments (a simulation stepped ten thousand times, a callback): a
  function of the demo's `accept/` runs beside the workspace's code in the
  same confined process and returns what it saw, which the check compares.
  Every probe call takes a timeout, so an endless loop fails its check instead
  of hanging the grade.
- A fixed mutant list per demo (`accept/mutants/`) and its engine,
  `demos/mutants.py`: what "done" means for a demo's checks. The reference
  passes, the skeleton fails, every mutant fails and every legal variant
  passes, each graded exactly as a workspace is. CI's new `demo-mutants` job
  runs every demo's list at Python 3.9 and Node 22.13.0.
- `demos/AUTHORING.md`, the contract a demo is written to;
  `demos/tests/test_runtimes.py` holds the framework to it.
- A fifth demo rule, no code that names the kit's files: its path in any
  spelling, `.claude-starter`, `installs.json` or a demo's `reference/`.
- `check.py --accept-only` runs the held-out checks alone on a folder, for a
  demo's own mutants runner; it prints no `RECORD:` line.
- A rule in both rules tiers, "No repo yet: make one, then offer GitHub":
  beginners were stalled by being asked for a repo they did not have. When a
  task needs git and the folder is in no repo (or only in a dotfiles repo at
  home), the agent runs `git init` itself and says so. Never in a folder that
  holds far more than one project, the same ones the installer refuses: the
  home folder or one that holds it (`C:\Users`, `/home`, `/Users`), Desktop,
  Documents, Downloads, the Windows folder, a drive root, or the kit's clone;
  there it proposes and makes `~/projects/<name>`. With no git name or email
  set, it asks the user for them before the first commit. After that first
  commit (`gh repo create --push` fails on a repo with none), it runs
  `gh auth status`, which only reads, asks the user to run `gh auth login` in
  their own terminal if GitHub is not connected (or points to
  https://cli.github.com when `gh` is missing), and offers
  `gh repo create <name> --private --source . --push`, run only on their yes.
  Declining GitHub never holds local work back. A test requires the heading in
  every tier.
- The `checkpoint` command gains a step 0: in a folder that is no git repo, it
  runs `git init` and says so, instead of stopping; step 5 makes the GitHub
  offer only once the commit exists.

### Changed

- `--guard-repo` takes a project folder, not only a repo. A folder that is not
  a git repo yet is made one: the plan shows a `git init (new repo)` step (a
  dry run writes nothing), and `--yes` runs `git init`, creating the folder if
  it does not exist yet, before the hooks go in. A folder inside a repo means
  that repo, as `guard.py install` already resolved it, so no repo is nested in
  another, and two folders in one repo install its hooks once. Two new folders,
  one inside the other, make one repo at the outer one. A repo git will not
  read (another owner's, under `safe.directory`) still counts as a repo, so
  none is nested in it, and a project inside a dotfiles repo at home gets a
  repo of its own. The home folder, a folder holding it, the Desktop,
  Documents and Downloads folders, the Windows folder and anything in it, a
  drive or filesystem root (a `subst` drive's too, checked before the path is
  resolved), a bare drive letter such as `C:` (the current folder on that
  drive), the kit's own clone (the one the installer runs from, or
  `~/.claude-starter`), a file and a path inside a `.git` folder are refused
  with exit 2 before anything is written. Folders are compared as the
  filesystem sees them, so a case variant of the home folder on macOS is still
  refused. The installer is the one place that runs `git init`; `guard.py
  install` still needs an existing repo. The For-you block says when the
  installer made a repo, without git's branch-name hints, and the install
  record keeps the repo's root.
- The install flow (`README.md`, `AGENTS.md`, the installer's stop line and the
  `starter-update` command) asks which project folder the user works in for the
  commit guard, never for a repo, and suggests `~/projects/<name>` when there
  is none. `--no-guard` stays, and `--yes` with neither still exits 2.
- The walkthrough's "Try it on a demo" and "Your first hour" steps no longer
  require a repo of your own: the agent makes one in a plain project folder.
- The update notice is asked about instead of left to a skippable line at the
  end of the install. The install flow (`README.md`, `AGENTS.md` and the
  installer's stop line) asks "Get a notice when a new kit version is out?",
  recommending yes, with the plan's other required questions; after the
  install the agent records the answer with `starter.py notices on` or `off`.
  The stop line asks it only while no answer is recorded, and the installer
  itself never waits on it. The For-you item stays as the fallback while the
  answer is unrecorded, and now says the agent runs the line when it asked.
  `/starter:setup` gains a step that asks the same question when the record
  has no answer or there is no record (an install made before v0.4.0).
  `checkpoint` runs `update_check.py --remind`, which prints a one-line
  reminder instead of the notice while the answer is unrecorded, record
  missing included, and nothing once it is; the checkpoint never waits for
  the answer. The SessionStart hook and `lanes` do not remind.
  `starter.py notices on|off` with no install record now starts one holding
  the answer and the clone, instead of exiting 2: a Claude Code plugin
  installed before v0.4.0 has no record and no update writes one for it, so
  its answer could not be stored and checkpoint reminded at every run.

- With nothing measured, `demo pick` suggests the small demo with the fewest
  held-out checks (Roulette Loom), not the first small one by title.
- A check that Node's permission model refused says which access it refused
  and the flag that would allow it, on Node 22.13 as on newer releases; 22.13's
  own message names no flag.
- CI's demos job gains a leg at the floors, Python 3.9 and Node 22.13.0.
- `demos/MEASURING.md` says what a Python workspace can still reach. Python has
  no permission model, and your home folder is in reach (on Windows the
  temporary folder is inside it; `%LOCALAPPDATA%` and the user database name
  it), its install record names the clone, the process list names it too, and
  the workspace's own rules file (Python demos) or package.json test script
  (Node and mixed demos) names the launcher by its clone path.
  A Python workspace that looks the kit up that way and runs its reference can
  PASS, locally and in CI's re-grade, so a Python or mixed run's workspace is
  read before its row is committed.

## [0.6.0] - 2026-11-16 (never tagged; shipped in v0.7.0)

### Added

- Demos (`demos/`): small projects your agent builds in a new folder from a
  brief, graded by held-out checks kept in the kit, for trying the whole chain
  (plan, build, test, verifier, checkpoint, guarded commit) without a repo of
  your own. Two ship: Roulette Loom (rolling-circle curves drawn by an animated
  pen, in the browser) and Break the verifier (an app reported finished whose
  own tests pass, so the verifier has to find out it is not). The launcher
  gains `demo pick`, `demo start <name>` and `demo check <name>`.
  - `demo start` makes `~/agent-demos/<name>` (or `--dir`): the skeleton, the
    brief, the tool's repo rules file, a `package.json` whose `test` runs the
    held-out check, a git repo with one commit, and the commit guard's git
    hooks. What it writes names the demo by its id and its app (`fair-share`,
    Fair Share), never by a title that says what the demo tests. It refuses
    before writing anything: a folder that is not empty, a path the `test`
    script cannot quote, or a tool with no install recorded exits 2, a folder
    or `.git/hooks` it cannot write exits 3 with the command for your own
    terminal, and with no Node 22.13 or newer it prints this OS's install
    command and stops. It never runs a package manager. Outward steps (a private
    GitHub repo, a push) are printed, each for its own yes, and so is the
    `demo check` line you grade it with yourself, since the agent can change
    what `npm test` runs.
  - `demo check` grades a copy of the workspace's plain files: the kit's
    `demos/<name>/accept/`, then four rules: one test entry point (`test` must
    name this kit's own files), no binary assets (base64 wrapped across lines
    included), original names (`demos/denylist.txt`) and no verbatim copy of
    the reference solution (a paraphrase passes). The workspace's code runs in
    Node processes of its own, never in the one that asserts, under Node's
    permission model, so it can read only that copy: a module that re-exports
    the kit's reference fails to load. Node and git are started by full path,
    never from the workspace. It prints `PASS k/n` or `FAIL k/n`, a
    `NOT CHECKED:` line, a line saying that a local grade is feedback, not
    proof, and a `RECORD:` line in the shape of a `Verified:` trailer with the
    kit's commit and the hash of the files that grade the demo. It refuses to
    grade while those files differ from the clone's last commit, and it hashes
    them in a temporary object store, so it writes nothing to the clone.
  - `demo pick` asks how many dollars you want to spend, then says what a demo
    really costs on your plan (`core/plans.json`), with numbers only from runs
    measured on that tool and plan (`demos/costs.json`, empty in this release).
    Unmeasured, it says "not measured yet" and suggests a small demo.
    `demos/MEASURING.md` says how a run is measured. A run is admitted to
    `costs.json` only after CI re-grades its committed workspace (a git bundle
    in `demos/runs/`) with a clean copy of the kit at the run's commit, since
    anything with a shell on the measuring machine could have changed the
    local grade.
- Onboarding gains step 6 of 8, "Try it on a demo", and its welcome now offers
  practice on your own repo, or on a demo if you have none or want to test the
  install first.
- CI runs the demos' tests on the newest Node 22, on Ubuntu and Windows: each
  reference solution passes its checks, each skeleton fails them, and a planted
  off-by-one in a reference fails them.

### Changed

- `MODELS.md` is the only file that recommends models; `demos/costs.json`
  names the model each measured run used.
- `scripts/vocab.py` gains each tool's repo rules file and the command that
  opens a session in a folder, and `install.py`'s stop line and write refusal
  take their wording from the caller, so the demo scripts end the same way the
  installer does.

## [0.5.1] - 2026-11-15

### Fixed

- `install.py --tool opencode` failed on OpenCode 2 (`@opencode/cli` 2.x)
  after writing every file: its load check ran `opencode agent list`, which
  2.x removed, and exited 1 with "load check FAILED". The check now reads
  the version from `opencode --version` and asks each major its own way. 1.x
  is checked as before. 2.x is asked through `opencode api` (`agent.list`,
  `skill.list`, `command.list`) against a private `opencode serve` the check
  starts on a loopback port with a fresh password and stops afterwards, so it
  never reads a background service that started with another config. It
  re-reads each list until two answers agree, because a 2.x server's first
  answers come before discovery finishes. It matches each skill by the file
  this install wrote as well as by name: 2.x also loads `~/.claude/skills`,
  one skill per name, so a same-named skill there could stand in for a
  missing kit skill. Project config is off for the check, so a `.opencode` or
  `.claude` folder above its working directory does not count. A major other
  than 1 or 2 fails the check and names the version. Every opencode call has
  a timeout, and a process left behind cannot stall one.
- The check's summary line names the OpenCode version:
  `passed (loaded by opencode) version 2.3.0`.
- The closing block's self-check named `opencode agent list` only. It now
  gives `opencode debug agents` for 2.x as well.

## [0.5.0] - 2026-11-15

### Added

- `onboard`: an onboarding walkthrough for every tool, one step per run. It is
  `/starter:onboard` in Claude Code, `$onboard` in Codex, `/onboard` in OpenCode,
  Cursor, Copilot, Antigravity and Junie, and `commands/onboard.md` elsewhere.
  It runs `starter.py onboard <n>`, which prints step `<n>` of that tool's own
  walkthrough and ends with the command for the next step. Each tool's copy
  passes its own `--tool`, except the copy Codex, Cursor and Copilot share in
  `~/.agents/skills`: that one takes the tool from the install record, and
  with several installed it lists each one's command and stops for
  `--tool <id>`. Claude Code's copy sets `disable-model-invocation: true`, and
  Codex's ships `agents/openai.yaml` with `allow_implicit_invocation: false`.
  Showing the last step sets the record's `onboarded_at`. The installer's
  closing block names the command for Claude Code, OpenCode and Codex.
- `core/`, the one source for what is written once for every tool: the
  `onboard` command, the walkthrough (`core/onboarding/`: steps shared by every
  tool, plus each tool's own; Claude Code and OpenCode have their own version of
  every tool-specific step) and the plans each tool's walkthrough offers
  (`core/plans.json`). The build renders them per tool, and renders
  `plugins/starter/commands/onboard.md` and the root `ONBOARDING.md` for Claude
  Code; it never deletes a hand-written plugin file.
- A two-way term check (`core/terms.json`) in every build, `--check` included:
  a word that belongs to some tools fails the build when it shows up in another
  tool's output. It covers each tool's name, CLI and config folder, Claude model
  names, `ChatGPT`, `AGENTS.md`, and every form of a kit command (`/starter:x`,
  `/x`, `$x` and the prompt file). Leaks that predate it are listed in
  `core/terms.baseline`, which may only shrink.

### Changed

- `ONBOARDING.md` is generated, with a neutral title, and is Claude Code's copy
  of the walkthrough; it links every other tool's copy.
- The adapter build's one-way deny list is gone: its vocabulary rows moved to
  `core/terms.json`, and its frontmatter and commit-guard checks stay as lints.

### Fixed (from the Codex field report)

- A Codex user's onboarding asked which Claude plan they had. Each tool's
  walkthrough now offers only its own plans: Pro, Max, Ultra, Team or
  Enterprise, or an API key in Claude Code; a ChatGPT plan or an API key in
  Codex; connected providers in OpenCode.

## [0.4.0] - 2026-11-15

### Added

- `starter-update`: one command, in every supported tool, that updates the kit.
  It is `/starter:starter-update` in Claude Code, `/starter-update` in OpenCode, and a
  `starter-update` skill in Codex, Cursor, Copilot and Antigravity. It reads
  the install record, prints a plan from the newest release, stops, and applies
  only after a yes, pinned to that release (`--to <sha>`) and that plan
  (`--plan <id>`). The plan id proves a plan was printed, not that anyone read
  it.
- An install record at `~/.agents/starter/installs.json` and a launcher,
  `scripts/starter.py` (`status`, `update`, `notices on|off`).
- `install.py --update`, `--plan-update --kit-root`, `--to`, `--plan`,
  `--offline` and `--no-guard`.
- An opt-in update notice (`scripts/update_check.py`): at most one line a day
  when a newer release is out; silent offline; it never updates anything.
  Claude Code runs it at session start; `checkpoint` and `lanes` run it first
  in every other tool.
- `kit.json`, the one home of the kit's name and version.
- The adapter build refuses a ported command named like a tool's built-in
  command (OpenCode's `/update` updates OpenCode itself).
- CI: an install made by v0.3.1's installer is updated by the current one, and
  a second update writes nothing.
- Codex: the `checkpoint`, `lanes` and `starter-update` skills each ship an
  `agents/openai.yaml` with `policy.allow_implicit_invocation: false`, so Codex
  does not start them on its own; the installer checks its shape.

### Changed

- Updating is `starter-update`, not `git pull` and a re-run of the installer.
- `--yes` needs an answer about the commit guard: `--guard-repo <path>` or
  `--no-guard`. With neither the install exits 2 and writes nothing.
- `--yes` without `--plan <id>` exits 2 when the plan holds a migration, a move,
  a delete or a git step. A plain reinstall still works with `--yes`.
- A re-run with the same `--guard-repo` leaves the repo's hooks alone when they
  and the guard copy they call are current.
- `--dry-run` wins over `--yes` for `--update` too: it only plans.

### Fixed (from the Codex field report)

- An agent could install without asking which tier. The dry run now ends with
  a stop line telling the agent to show the plan, ask, and end its turn.
- A sandboxed session could install into one chat's environment. Every
  destination is probed first; if one is not writable the installer writes
  nothing and exits 3. It never falls back to a project-local install.
- Every successful install ends with a "For you (the person at the keyboard)"
  block: restart, how to check the rules loaded, and whether the commit guard
  is installed.
- Codex warns when a non-empty `AGENTS.override.md` would hide the rules.
- Non-Claude builds no longer claim the commit guard checks commits unless it
  was installed with `--guard-repo`; a lint rejects the unconditional claim.
- The full tier gains the confirm-before-outward-facing rules; a test lists the
  rule headings both tiers must carry.
- `report.py` asks before submitting an issue.
- The full rules raise the model and effort ladder one rung and pace usage
  across the week.

### Migrations

None.
