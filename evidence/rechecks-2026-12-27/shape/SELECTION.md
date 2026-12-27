# Offline selection for the paired runner

On 2026-12-27 both temporary maps gave the same answers in 12 calls to the real
`core/scripts/select-reach.mjs` selection function. Each call supplied **one synthetic changed path**.
The probe took the #16 inventory at `b4e52f65143d5ae920364cff91db03074d42e219` and overlaid the
typed paired tests and tools in memory. It evaluated the matching terms of the parsed
`.github/workflows/observer.yml` at #26 `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`.
It did not run a Git diff, Actions, preparation, packaging or the packaged hooks.

| One changed path per call | Selection | Native condition | Prepare and live path condition |
| --- | --- | --- | --- |
| `tests/guest.hpp`, `tests/automatic.hpp`, `tests/turns.inc` | `all` | `all` | `all` |
| `tests/test_results.py`, `tools/results.py`, `tools/live.py` | Six proof entries | All five native terms matched | `tests/live.cpp` |

The exact named RUN value, including boundary spaces, was
`" tests/live.cpp tests/observer.c tests/test_party_trial.py tests/test_results.py tests/test_setup.py tests/test_verify.py "`.
The six entries are always included by `select.proof`. The other three files are in the nine-path
test inventory but lack language readers, so each triggers the whole-suite fallback
(`select-reach.mjs` lines 116–143). Neither map yields a named header or turn list here.
**No case exercises the separate literal `tests/turns.inc` condition.**

The source includes `live.cpp → automatic.hpp → guest.hpp` and `live.cpp → turns.inc`.
The live driver also reads the turn list. The Python reader follows `test_results.py → live.py → results.py`.
The selector also counts text references, including the mention of `tools/live.py` in a setup
diagnostic. Its graph alone cannot establish which code ran.

For an eligible job with prior steps successful, lines 44–82 set `NATIVE=1`, prepare inputs
and request live execution with `--with-native`. Preparation has the default success guard.
Live requires `!cancelled()` and the path match. A failed or skipped preparation adds
`--unprepared` when live runs. The fallbacks at lines 87 and 102 require a skipped live step.
These are local predicate checks and source readings. Hosted status, environment propagation
and push reuse remain unverified.

The guarded #16 baseline passed 388 C checks and 10 Python tests. The first paired run lacked
the audit fixture and reported 414 passes and one failure. With the #16 fixture it passed 415.
A separate run with the exact typed audit (`cbbea8290affddbe5211447f5f9e586428a09392415ecc2ac68cb6e79615a433`)
passed 388 C checks and 27 Python tests, zero failures or unrun cases.

The inert `selection-probe.mjs.txt` pins the selector, both maps, workflow and 14 source files.
Run one map per process (`merged`, then `header`) under the offline guard with Node v24.22.3,
a clean environment, `CORE_PACKAGES_UNREACHED=1` and `CORE_PRIVATE=false`. The preinstalled
root and parser package records matched their locks. The workflow reads `core/.node-version`, which names 26.14.0 on #16.
