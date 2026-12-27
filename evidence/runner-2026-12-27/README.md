# When a Python test passes without entering its body

Historical #18 evidence at #26 head
`fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. A plain unittest.TestCase
can return a generator or coroutine without running its assertions.
V4 promotes DeprecationWarning from unittest.case to a test error
during suite execution. This also rejects other non-None returns.
V4 includes v3. Apply each only to the original head, never in sequence.
This comparison is independent of #16 and proves no integration result.

## Offline replay

Use a clean, trusted, disposable Linux Git checkout of that head with
local objects, executable storage, Git, GNU Make, GNU patch, a C11
toolchain, Python 3.12 or 3.13 and libseccomp.so.2 with filtering allowed.
Disconnect first. No prepared cache or game data is needed. The replay
compiles and runs native tests in temporary exports. The guard denies
socket and connect calls, checks socket denial and provides no filesystem
isolation.

Inspect the text before use. In a private ignored build/ directory put
`proposal-26-fe04a9a4-v4.patch.txt` and `verify_returns.py.txt` plus
these three files from the [first archive](https://github.com/HaakTuah/trinity-ai/tree/b4ee4c9578363bfe2f428dae4a3afb6ca734a82e/evidence/2026-12-27/runner)

- `offline.py.txt`
- `proposal-26-fe04a9a4-v3.patch.txt`
- `test_zz_replay.py.txt`

Remove only each final .txt when copying. Preserve LF and verify SHA-256
against the first archive's README and the two values below.

```text
e5f4aeb9522045479655df9e99553b3c75674f91cdf6c5d4d130ea267a7ca5b5  proposal-26-fe04a9a4-v4.patch
08f8c53c3543bcd4a4bc285fe076bacf53b842692cc7dda24c4dcec2c39521c0  verify_returns.py
```

From the checkout root use a clean shell with core dumps disabled and
umask 077. Create an empty private build/tmp. Set PATH to trusted
absolute directories only, with the intended python3 first and the
required system tools available. Keep PATH identical throughout.
With the guard restored here, the invocation is

`env -i PATH="$PATH" TMPDIR="$PWD/build/tmp" HOME="$PWD/build/tmp" LC_ALL=C.UTF-8 python3 -IB build/offline.py python3 -IBS build/verify_returns.py`

The driver prints its own Python version. It does not verify each child.
An explicit interpreter for the driver alone can mislabel runs because
Make and the combined command find python3 on PATH.

## Observed on CPython 3.12.14 and 3.13.5

Each interpreter ran seven v3 probes and nine v4 probes, 32 in all.
Both ran clean, the two unentered bodies under three warning settings,
False and async-generator returns together, valid async and subtest
controls, then controls with a skip. V4 also ran the earlier cleanup
failure and an unprepared combined check.

- Native exit 0 meant the runner accepted the suite. V3 accepted both
  unentered bodies by default and with warnings ignored, reporting
  409 passes. With warnings set to error it exited 2.
- Native exit 2 signaled failure. V4 reported 408 passes and two errors
  in all three modes. Both versions accepted valid controls and rejected
  a skip. V4 retained the earlier assertion across a zero-exit cleanup.
- Combined exit 1 also reflects 36 unprepared trials. The driver checked
  the two Python errors separately. No packaged trial ran.

Verifier exit 0 means the expected outcomes matched, including false
passes. A separate direct probe showed that a fixture installing its own
ignore filter in setUp could still hide a generator on both interpreters.

Prepared by Codex.
