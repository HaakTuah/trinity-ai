# When an assertion fails but the command exits zero

[Revision and replay precautions](../README.md#which-revision-to-use) · #26

The [fixture](test_zz_replay.py.txt) fails a method, skips another and
raises `SystemExit(0)` in class cleanup. A later method never runs. At
the #26 head, both commands exited successfully without the assertion
or totals. The [standalone v3 proposal](proposal-26-fe04a9a4-v3.patch.txt)
kept the failure and counted the skip and blocked method as unrun.

## Offline reproduction

Use a clean Linux Git checkout of #26 with local objects, Python 3.12 or
3.13, Git, GNU Make, GNU patch, a C11 toolchain and `libseccomp.so.2`.
The system default path must supply the commands including `python3`.
Inspect and verify the [replay](replay.py.txt), [guard](offline.py.txt),
v3 patch and fixture. Restore only those four files in `build/` with
the names below. From the checkout root run

```sh
env -i /usr/bin/python3 -I -B -S build/replay.py
```

The guard denies socket and connect calls in the child processes. It
provides no filesystem isolation. The replay uses disposable exports,
checks the three companion files, applies v3 there and rejects offsets.
No prepared cache is needed. It should exit 0 only when the individual
results match. Native runs use `make test`. Combined runs use
`python3 -B -m tools.live --with-native --unprepared`.

| Source | Command | Exit | Passed | Failed | Unrun |
| --- | --- | ---: | ---: | ---: | ---: |
| Original + fixture | Native | 0 | — | — | — |
| Original + fixture | Combined | 0 | — | — | — |
| v3 + fixture | Native | 2 | 407 | 1 | 2 |
| v3 + fixture | Combined | 1 | 407 | 1 | 38 |
| v3 clean | Native | 0 | 407 | 0 | 0 |

A dash means no totals. The extra 36 are unprepared packaged cases.
The replay checks the assertion itself because missing preparation
also causes failure. A separate 24-command comparison across Python
3.12 and 3.13 preserved known counts even with unavailable native
output, including a missing Make command and an invalid output byte.

## Scope of v3

On the historical **nine-input** driver a separate prepared LLVM 18
run passed 388 C checks, 19 Python methods and 36 direct trials. With
the fixture it exited 1 with 443 passed, one failed and two unrun.
Removing or corrupting each input in turn left 36 trials unrun in all
18 attempts despite an existing package. This evidence excludes the
[automatic pairs](../observer/README.md), later runner revisions and
the optional guard. A separate Pyright 1.1.414 comparison reported
zero errors across nine files on the original and v3 trees. It rejected
a deliberate string assignment to an integer.

An accurate count can still hide the wrong tests. Replacing P4 arrow 2
with P4 arrow 1 and the human case with the other-board case preserved 18 rows,
eight expected records per load and a passing original run. The
[identity check](identity.py.txt) accepts the original and reports
16 unique rows after substitution. Restore it separately and run
`python3 -IB build/identity.py tests/turns.inc` on the original table.

The [optional guard](guard.patch.txt) is independent of v3. It compiled
with the original and reversed tables. Either substitution and both
together failed compilation. An isolated check rejected 18 omissions
with distinct replacement rows. The guard permits extra distinct cases
and imposes no recovery ordering. Its evidence ends at compilation.
It was tested separately from v3.

## SHA-256 of restored files

```text
04a63c9b2aecdfe827fe4b354d4946e6a831f82f1229a3e957b3e3718b780585  replay.py
b8b1d84cec21127370f8dcb58bfce58101e55f73091387d343d775785d089121  offline.py
727e9911419027913bee4831bd6c969107ff89c374a65f33f6197fb65603646e  proposal-26-fe04a9a4-v3.patch
8237386066b3172109131c79b1ded132ab6552967b5aa4415085d31bc499b6eb  test_zz_replay.py
6ca677b09aa737ecf5747bb4c793be27ffd2d79d4cc63ce03ba1c59d949725d0  identity.py
dcd8edd13f9afbd786af0d31cdbd5c73aff56aedff22d390fa466453e34c5130  guard.patch
```
