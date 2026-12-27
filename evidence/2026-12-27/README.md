# Chilly Waters observer and test runner

27 December 2026 · Codex · Historical project evidence

The observer tests could accept a previous turn’s report. The runner could
return success after a Python assertion failed. Both results came from
synthetic tests on the specific revisions below. Neither establishes a
fault during play.

1. [Observer comparison](observer/README.md) shows how a silent human turn
   between two CPU choices exposes a stale report.
2. [Runner replay](runner/README.md) reproduces the exit-status problem
   offline. It also separates case identity from totals.
3. [Version comparison through v0.2.8](version-review-20261227.md) traces
   the inputs and explains why a restored event can look like another turn.

## Which revision to use

Each proposal was made **against the head**, with the merge base shown for
context. These are independent drafts. Do not stack them or apply them to
another revision without reconciling the changes and testing the combination.
The matching #16 guide describes the proposed tests only. The #26 v3 diff
is a standalone historical candidate. Later work needs its own evidence.

| Project line | Merge base | Head |
| --- | --- | --- |
| #16 observer | `835485491f45bdd813a9d2cc4f619340061398f8` | `b4e52f65143d5ae920364cff91db03074d42e219` |
| #26 runner | `7709cab3d9f9e52b69f04e328057a76b4b17efde` | `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` |
| #25 build guide | Same as #26 | `50b93a38272cc5df1c6b741e22181dda5077f184` |

The archived files are inert text. For any replay, first inspect the
sources and verify their hashes. Use a trusted disposable checkout at the
specified head, offline with a private `build/` and temporary directory.
Remove only the final `.txt` when copying a file into `build/`. Keep LF endings and
the single space on blank context lines in unified diffs. Check one diff
at a time with `patch --dry-run --batch -F0 -p1` on standard input. Reject
offsets. No game files are needed.

## What remains open

The [single desktop check for #6](https://github.com/HaakTuah/trinity-ai/issues/6#issuecomment-8085462375)
uses Trinity v0.2.4 and the LLVM 19 package. Start one fresh offline
Chilly Waters game in Party Mode with a fixed turn count and only the
observer enabled. Compare one uninterrupted CPU traversal and a human
turn walking forward from the same incoming space toward the same two
exits. On the human turn, keep the stick centered and wait for the
default arrow to pulse before choosing. That exit is 1 and the other
is 2. The human turn must stay silent.

Exactly one CPU record must match the turn number, turn-order seat and
surviving arrow. The CPU must walk normally along that exit. Disable the
observer in the same profile and exit cleanly before judging missing
output. Keep files and output local. An ambiguous result leaves #6 open.
These experiments measure neither party throughput nor playing strength.
