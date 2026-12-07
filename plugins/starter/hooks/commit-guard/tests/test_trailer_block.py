"""has_record agrees with git about where a commit message's trailers are.

The oracle is git itself: `git interpret-trailers --parse --no-divider`, the parse `git log --format=%(trailers)`
applies to a commit message (a commit message has no patch part, so a `---` line in it is not a divider).
The guard's verdict on each message must equal "git's parse holds a Verified:/Unverified: record line".
"""
import os
import random
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

GUARD_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GUARD_DIR))
import guard as G  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is the oracle and is not installed")

SCISSORS = "# ------------------------ >8 ------------------------\n"
DIFF = ("# Do not modify or remove the line above.\n# Everything below it will be ignored.\n"
        "diff --git a/app.py b/app.py\nindex 1111111..2222222 100644\n--- a/app.py\n+++ b/app.py\n"
        "@@ -1 +1 @@\n-old = 1\n+new = 2\n")
SOB = "Signed-off-by: Dev <dev@example.test>\n"
PROSE3 = "first line of prose\nsecond line of prose\nthird line of prose\n"

# (case id, message, git's verdict). The verdicts are pinned so a git release that changes the rule fails loudly
# here rather than silently moving the guard.
CASES = [
    ("all-trailers", "Fix retry\n\nVerified: pytest -> 3 passed\n", True),
    ("all-trailers-two", "Fix retry\n\nReviewed-by: A <a@example.test>\nVerified: make test -> ok\n", True),
    ("unverified-only", "Fix retry\n\nUnverified: reasoned about the retry path\n", True),
    ("prose-25pct-no-sob", "Fix retry\n\n" + PROSE3 + "Verified: pytest -> ok\n", False),
    ("prose-50pct-no-sob", "Fix retry\n\nsome prose\nVerified: pytest -> ok\n", False),
    ("prose-75pct-no-sob", "Fix retry\n\nsome prose\nReviewed-by: A <a@example.test>\nVerified: pytest -> ok\n",
     False),
    ("prose-29pct-with-sob", "Fix retry\n\n" + PROSE3 + "fourth\nfifth\n" + SOB + "Verified: pytest -> ok\n", True),
    ("prose-25pct-with-sob", "Fix retry\n\n" + PROSE3 + "fourth\nfifth\nsixth\n" + SOB + "Verified: pytest -> ok\n",
     True),
    ("prose-22pct-with-sob", "Fix retry\n\n" + PROSE3 + PROSE3 + "seventh\n" + SOB + "Verified: pytest -> ok\n",
     False),
    ("prose-with-cherry-pick", "Fix retry\n\nsome prose\nmore prose\n(cherry picked from commit 0123456789abcdef)\n"
     "Verified: pytest -> ok\n", True),
    ("sob-without-record", "Fix retry\n\nbody\n\n" + SOB, False),
    ("folded-record", "Fix retry\n\nVerified: pytest tests/\n  -> 3 passed\n", True),
    ("folded-record-tab", "Fix retry\n\nVerified: pytest tests/\n\t-> 3 passed\n", True),
    ("continuation-above-trailers", "Fix retry\n\n  indented line\nVerified: pytest -> ok\n", False),
    ("continuation-of-other-trailer", "Fix retry\n\nVerified: pytest -> ok\nNote: a long\n  wrapped note\n", True),
    ("indented-record-only", "Fix retry\n\n  Verified: pytest -> ok\n", False),
    ("comment-between-record-and-prose", "Fix retry\n\nVerified: pytest -> ok\n# a comment\nsome prose\n", False),
    ("comment-inside-trailers", "Fix retry\n\nVerified: pytest -> ok\n# a comment\nReviewed-by: A\n", True),
    # A comment line counts the continuation lines below it as non-trailer lines, so they are not dropped.
    ("comment-above-continuation", "Fix retry\n\nVerified: pytest -> ok\n# note\n  cont\n", False),
    ("editor-template-comments", "Fix retry\n\nVerified: pytest -> ok\n\n# Please enter the commit message.\n"
     "# Lines starting with '#' will be ignored.\n", True),
    ("trailing-blank-lines", "Fix retry\n\nVerified: pytest -> ok\n\n\n\n", True),
    ("trailing-whitespace-lines", "Fix retry\n\nVerified: pytest -> ok\n   \n\t\n", True),
    ("no-final-newline", "Fix retry\n\nVerified: pytest -> ok", True),
    ("crlf-all-trailers", "Fix retry\r\n\r\nVerified: pytest -> ok\r\n", True),
    ("crlf-prose-25pct", "Fix retry\r\n\r\none\r\ntwo\r\nthree\r\nVerified: pytest -> ok\r\n", False),
    ("crlf-folded-record", "Fix retry\r\n\r\nVerified: pytest\r\n  -> ok\r\n", True),
    ("single-paragraph", "Verified: pytest -> ok\n", False),
    ("subject-then-record-no-blank", "Fix retry\nVerified: pytest -> ok\n", False),
    ("record-not-last-paragraph", "Fix retry\n\nVerified: pytest -> ok\n\ntrailing prose\n", False),
    ("record-without-arrow", "Fix retry\n\nVerified: tests pass\n", False),
    ("empty-unverified", "Fix retry\n\nUnverified:\n", False),
    ("other-key", "Fix retry\n\nVerified-by: me -> ok\n", False),
    ("space-before-colon", "Fix retry\n\nVerified : pytest -> ok\n", True),
    ("upper-case-key", "Fix retry\n\nVERIFIED: pytest -> ok\n", True),
    ("key-with-space-is-prose", "Fix retry\n\nTested on: linux\nVerified: pytest -> ok\n", False),
    ("digit-led-keys", "Fix retry\n\n1st-reviewer: a\n2nd-reviewer: b\n3rd-reviewer: c\n4th-reviewer: d\n"
     "Verified: pytest -> ok\n", True),
    ("empty-value-trailers", "Fix retry\n\nVerified: pytest -> ok\nAcked-by:\nTested-by:\nCc:\nFixes:\n", True),
    ("dash-divider-in-body", "Fix retry\n\nbody\n---\n\nVerified: pytest -> ok\n", True),
    ("scissors-commit-v", "Fix retry\n\nVerified: pytest -> ok\n" + SCISSORS + DIFF, True),
    ("scissors-record-below-cut", "Fix retry\n\nbody\n" + SCISSORS + "\nVerified: pytest -> ok\n", False),
    ("old-conflicts-block", "Fix retry\n\nVerified: pytest -> ok\n\nConflicts:\n\tapp.py\n\tlib.py\n", True),
    # git ends an unterminated last line with a newline before reading it, and matches `Conflicts:` only with one.
    ("conflicts-line-unterminated", "Fix retry\n\nVerified: pytest -> ok\n\nConflicts:", True),
    ("unicode-line-separator", "Fix retry\n\nprose\u2028Verified: pytest -> ok\n", False),
    ("form-feed-in-prose", "Fix retry\n\nprose\x0cVerified: pytest -> ok\n", False),
    # git's isspace is space, tab, LF and CR: a line holding only a form feed or a no-break space is not blank.
    ("form-feed-only-line", "Fix retry\n\nprose\n\x0c\nVerified: pytest -> ok\n", False),
    ("nbsp-only-line", "Fix retry\n\nprose\n \nVerified: pytest -> ok\n", False),
]


@pytest.fixture(scope="module")
def git_env(tmp_path_factory):
    """git with no user or system config (a trailer.* setting would change the parse), outside any repo."""
    home = tmp_path_factory.mktemp("home")
    e = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    e.update(HOME=str(home), XDG_CONFIG_HOME=str(home), GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
             GIT_CEILING_DIRECTORIES=str(home.parent))
    return home, e


def git_says(git_env, message: str) -> bool:
    cwd, env = git_env
    p = subprocess.run(["git", "interpret-trailers", "--parse", "--no-divider"], input=message.encode("utf-8"),
                       capture_output=True, cwd=str(cwd), env=env, timeout=60)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    out = p.stdout.decode("utf-8", "replace").split("\n")
    return any(G.VERIFIED_RE.match(l) or G.UNVERIFIED_RE.match(l) for l in out)


@pytest.mark.parametrize("message,want", [c[1:] for c in CASES], ids=[c[0] for c in CASES])
def test_has_record_matches_git(git_env, message, want):
    assert git_says(git_env, message) == want, "git's verdict moved: re-read trailer.c before changing the guard"
    assert G.has_record(message) == want


# Line shapes for generated messages: every branch of git's block finder and parser, in any order.
POOL = [
    "Verified: pytest -> 3 passed", "Unverified: reasoned only", "Verified: no arrow here", "Verified : make -> ok",
    "Reviewed-by: A <a@example.test>", "Signed-off-by: Dev <dev@example.test>", "Signed-off-by:Dev",
    "(cherry picked from commit 0123456789abcdef)", "Fixes:", "1st: x", "-x: y", "Key with space: v",
    ":leading colon", "plain prose", "more prose, with: a colon later", "  continued", "\t-> 4 passed", "# comment",
    "", "", "", "   ", "---", SCISSORS.rstrip("\n"), "Conflicts:", "\tpath.c", "Verified: x\u2028y -> z",
]


def generated(n: int, seed: int):
    """Seeded messages. A CRLF message never holds the scissors line: Git for Windows (2.54) cuts at a scissors line
    ending in CR LF and upstream git (2.53 on Linux) does not, so git has no one answer there. The guard follows
    upstream (test_scissors_crlf_not_a_cut)."""
    rng = random.Random(seed)
    for _ in range(n):
        nl = "\r\n" if rng.random() < 0.15 else "\n"
        pool = [l for l in POOL if l != SCISSORS.rstrip("\n")] if nl == "\r\n" else POOL
        lines = ["Subject line"] + [rng.choice(pool) for _ in range(rng.randint(0, 9))]
        yield nl.join(lines) + (nl if rng.random() < 0.8 else "")


def test_has_record_matches_git_on_generated_messages(git_env):
    """A seeded sweep over line-shape combinations no hand-written table covers."""
    wrong = []
    for msg in generated(300, seed=20261130):
        if G.has_record(msg) != git_says(git_env, msg):
            wrong.append(msg)
    assert not wrong, f"{len(wrong)} of 300 disagree with git; first: {wrong[0]!r}"


def stored_says(git_env, tmp_path, message: str, cleanup: str = "verbatim") -> bool:
    """git log's %(trailers) on a commit made from the message with `git commit --cleanup=<cleanup> -F`.
    verbatim stores it byte for byte; whitespace is what `-m` and `-F` get by default."""
    home, env = git_env
    env = dict(env, GIT_AUTHOR_NAME="T", GIT_AUTHOR_EMAIL="t@example.test", GIT_COMMITTER_NAME="T",
               GIT_COMMITTER_EMAIL="t@example.test")
    repo, msg = tmp_path / f"stored-{cleanup}", tmp_path / f"stored-{cleanup}.txt"
    msg.write_bytes(message.encode("utf-8"))
    for args in (["init", "-q", str(repo)],
                 ["-C", str(repo), "commit", "-q", "--allow-empty", f"--cleanup={cleanup}", "-F", str(msg)]):
        p = subprocess.run(["git", *args], capture_output=True, cwd=str(home), env=env, timeout=60)
        assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    p = subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%(trailers:unfold)"], capture_output=True,
                       cwd=str(home), env=env, timeout=60)
    out = p.stdout.decode("utf-8", "replace").split("\n")
    return any(G.VERIFIED_RE.match(l) or G.UNVERIFIED_RE.match(l) for l in out)


@pytest.mark.parametrize("message,want", [
    ("Fix retry\n\nVerified: pytest -> ok\n\nConflicts:", False),
    ("Fix retry\n\nVerified: pytest -> ok\n\nConflicts:\n", True),
    ("Fix retry\n\nVerified: pytest -> ok", True),
], ids=["conflicts-line-unterminated", "conflicts-line-terminated", "record-unterminated"])
def test_stored_message_read_as_git_log_reads_it(git_env, tmp_path, monkeypatch, message, want):
    """Pre-push and the post-commit hook judge commits already made, where git log's %(trailers) reads the stored
    bytes without ending the last line first. Only `--cleanup=verbatim` stores an unterminated message, so this is
    the one place the stored reading and the commit-msg reading (git commit ends the line) can differ."""
    assert stored_says(git_env, tmp_path, message) == want, "git's verdict moved: re-read trailer.c and pretty.c"
    monkeypatch.setattr(G, "record_required", lambda: True)  # whatever this machine's config.json says
    assert G.record_missing_msg(message) == (not want)


@pytest.mark.parametrize("message", ["\n\nVerified: pytest -> ok\n", " \t\n\r\nVerified: pytest -> ok\n",
                                     "\n\nFix retry\n\nVerified: pytest -> ok\n"],
                         ids=["record-only", "whitespace-and-cr-lines", "subject-and-record"])
def test_leading_blank_lines_dropped_as_git_commit_and_git_log_drop_them(git_env, tmp_path, monkeypatch, message):
    """git interpret-trailers keeps leading blank lines, so a record after them is not in the first paragraph and
    counts. git commit's cleanup drops them, and git log's %(trailers) starts after them even in a message stored
    verbatim, so there the record is the subject and the commit has none. The guard judges the commit, so both
    the commit-msg reading and the stored reading drop them; has_record alone still matches interpret-trailers."""
    want = message.lstrip(" \t\r\n").startswith("Fix")
    assert git_says(git_env, message), "interpret-trailers moved: re-read trailer.c"
    assert G.has_record(message)
    for cleanup in ("whitespace", "verbatim"):
        assert stored_says(git_env, tmp_path, message, cleanup) == want, f"git's verdict moved ({cleanup})"
    monkeypatch.setattr(G, "record_required", lambda: True)  # whatever this machine's config.json says
    monkeypatch.setattr(G, "record_cutoff", lambda: G.parse_dt("2000-01-01T00:00:00+00:00"))
    assert G.record_missing(message, None) == (not want)  # the commit-msg hook and the agent hook
    assert G.record_missing_msg(message) == (not want)  # pre-push and the post-commit hook


def test_scissors_crlf_not_a_cut():
    """Upstream git's wt_status_locate_end matches the scissors line only with a bare LF after it; Git for Windows
    also cuts at one ending in CR LF. The guard follows upstream. Under upstream git, cutting there would pass a
    record above the line that git stores followed by the diff, so the commit has no record. Under Git for Windows,
    not cutting can block a message git accepts, or pass one whose record sits below the line, which git drops from
    the stored message. Either needs a CR LF scissors line, which only an editor that rewrites the line endings of
    `git commit -v`'s file produces; test_guard.py checks the hook reads that file without newline translation."""
    assert G.has_record("Fix retry\r\n\r\nAcked-by: A\r\n" + SCISSORS.replace("\n", "\r\n")
                        + "Verified: pytest -> ok\r\n")
    assert not G.has_record("Fix retry\n\nbody\n" + SCISSORS + "\nVerified: pytest -> ok\n")


def test_long_continuations_take_linear_time():
    """A trailer folded over many lines once took quadratic time (each line appended to a growing str). The ratio
    of two sizes eight times apart is about 8 when linear and above 40 when quadratic; the best of three runs of
    each keeps a slow moment on a shared runner from deciding it."""
    import time

    def best(n):
        msg = "Fix retry\n\nVerified: pytest -> ok\nNote: x\n" + "  more\n" * n
        times = []
        for _ in range(3):
            t = time.perf_counter()
            assert G.has_record(msg)
            times.append(time.perf_counter() - t)
        return min(times)

    small, big = best(50_000), best(400_000)
    assert big / small < 24, f"50k lines {small:.3f}s, 400k lines {big:.3f}s: grows faster than linear"
