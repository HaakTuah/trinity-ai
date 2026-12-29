# Did each guest turn run and change its destination?

29 December 2026 · #10 · Local synthetic evidence only

Against #16 at `b4e52f65143d5ae920364cff91db03074d42e219` on `83548549`, apply
the [archived move proposal](https://github.com/HaakTuah/trinity-ai/blob/b4ee4c9578363bfe2f428dae4a3afb6ca734a82e/evidence/2026-12-27/observer/current-move.patch.txt)
first. Verified the archive's manifest against #1 and all 15 listed files.
[completion.patch.txt](completion.patch.txt) supplements that test alone.
No source or package change to the observer.

The archive already compares a line against the plain guest's completed
destination and checks its selected table entry. Both guest runs can still
agree on a byte they never wrote. The proposed check requires both bytes
to change during **each** guest execution. A valid store of an identical
value is inconclusive too. In these fixtures `prepare` starts the destination
bytes at 60 and 41. The check reads both bytes immediately before the
guest call, so preloading the selected byte also invalidates that trial.
Choose distinguishable starting bytes if future synthetic links coincide
with either sentinel. A real exit may legally retain a chain or space byte.
This requirement applies only to the synthetic store test.

The archived checker examines registrations. This supplement reuses its
18-row predicate on **finished calls**, separately per path and load.
Direct trials count after their assertions. An automatic comparison counts
only after both halves pass in order. The original rows must pass before
the two sets of three extra turns begin. Each overlap needs an immediate
supported recovery. Unrelated ordering stays free.

The two independent buckets are the loaded addresses `0x81000000` and
`0x81200000`. The direct path passes the relocated address. The automatic
path checks that address against its base before running. For each bucket
the guard requires eight distinct supported seat/arrow rows and ten
controls per path. Only the automatic path takes six more rows. For each
P1 pick in order, 0 then 1, it requires a baseline CPU, a table-driven human,
then a table-driven CPU. The guard checks all eight Trial fields and table
presence. The actual link values and record still come from the existing
guest comparison. Changing a table to an identical copy is outside the
row-identity check.

## Matched controls

Each run used a fresh process with the same LLVM 18 package, actual
LiveRecomp guests, automatic dispatch and direct callbacks. The first eight
changes below preserved the archived test's entire clean stdout byte for
byte. All target the second load. Each rejection was SIGABRT at the
named assertion, confirmed independently of the text printed on stdout.

| Single probe | Archive | With supplement |
| --- | --- | --- |
| Replace direct human with other-board control | Passed | Original coverage |
| Replace automatic human likewise | Passed | Original coverage |
| Insert human before direct triple recovery | Passed | Original order |
| Insert human before automatic sibling recovery | Passed | Original order |
| Skip original automatic human call, retain pair counter | Passed | Original coverage |
| Skip only its hooked half | Passed | Completed halves |
| Start with selected chain already present | Passed | Unchanged byte |
| Also branch past the guest chain store | Passed | Unchanged byte |
| Omit that store with the usual distinct starting chain | Selected-link assertion | Unchanged byte |
| Exchange the two supported recovery rows | Passed | Passed |
| Reverse the later CPU's link table at both loads | Passed, destinations reversed | Passed, destinations reversed |

The chain tests affect the later P1 CPU choosing arrow 2, in both arms.
The outer return remains 45. Changing the links changes the recorded
destinations without changing the arrow. The last two controls changed
stdout as expected. The probe leaves the mod alone.

## Repeat

For the clean baseline, leave the exact #16 copy unpatched. Under the
offline conditions below run `make test`, `make setup`, `LLVM=18 make package`,
then `LLVM=18 python3 -B -m tools.live`. Verify the digest below and 18
direct plus 18 paired cases at each load. Keep that copy separate.

Use separate trusted disposable copies with an empty private home and
temporary directory, no credentials, no network for any child, core dumps
off, and all 12 exact #16 inputs in `build/cache/`. Tested on x86-64 Linux
with CPython 3.13, LLVM 18.1.8 and the existing GCC tools. Verify each diff
with `patch --dry-run --batch -F0 -p1` on standard input, reject offsets, then
apply it with the same command minus `--dry-run`. Apply just the archived
diff for `before`. For `after` apply the supplement immediately afterward.
Copy [probe.py.txt](probe.py.txt) into each copy as `build/probe.py`.
From each root run `make test`, `make setup`, `LLVM=18 python3 -B -m tools.live`
and `LLVM=18 python3 -B build/probe.py before` or the corresponding `after`.
Stop at any failure. The probe compiles a temporary instrumented test with
the existing driver and checks the child status and output for each fault.

Separate clean driver runs passed 36 direct and 36 paired cases on #16,
36 direct and 48 paired on each proposal. Each native run passed 388 C
and ten Python checks. A first partial staging copy lacked the audit file.
Restoring that file fixed setup for its Python test. The archived replay
passed 77 checks and the archived C++ registration check compiled.
Fresh setup was shared across disposable copies. All three packages match
SHA-256 `0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10`.

The check observes changed final bytes. It cannot identify a particular
store or prove movement in Trinity. It credits the trial arguments at
completion and relies on the existing per-row assertions for their use.
No game, loader, rollback, LLVM 19, hosted or integration result follows.
Keep v0.2.4, #6 and the existing holds.
