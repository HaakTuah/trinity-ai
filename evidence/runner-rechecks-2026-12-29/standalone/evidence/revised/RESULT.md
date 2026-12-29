# #18 and #26 · Restore the same slotted method

29 December 2026 · Standalone experiment. The first fixture proposal can lose a real assertion on a repeated case. Its successful native run does not establish correct method restoration. Use the additional [slot correction](slots.patch.txt) for the results below.

With a same-named entry hidden in the instance dictionary, `patch.object` saved that entry and restored it into the slot. The second invocation ran a different function. The correction saves, replaces and restores the slot through its own descriptor. It also checks declared hooks without evaluating a property or requiring a populated slot before setup.

CPython 3.12.14 and 3.13.5 agreed. Totals are passed, failed and unrun.

| Witness | First proposal | With correction |
| --- | --- | --- |
| Real discovery, same case twice, failing second assertion | Original then fallback, assertion lost, overall 390/0/0 exit 0 | Original twice, assertion visible, overall 389/1/0 exit 1 |
| Restored slot identity | Lost after invocation one | Preserved across both calls, dictionary fallback unchanged |
| Two cases whose setup supplies a teardown slot | Neither entered, Python 0/0/2, suite failed | Both setups, bodies and cleanups ran in order, Python 2/0/0, suite passed |
| Same, teardown property reading a cleanup created in setup | Same failure | Same success |
| Full native checks including two new regressions | 416/2/0, make exit 2 | 418/0/0, make exit 0 |

Stock unittest ran the original twice with one visible failure and exit 1. In both driver commands C passed 388/0/0. The corrected full suite includes 30 Python methods. The explicit unprepared combined command gave 418/0/36, exit 1.

## Replay

Follow the [first proposal's recovery instructions](../RESULT.md) at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. Keep the typed copy and first candidate separate. Use fresh destinations, run with each Python first on PATH, and expect the first make command to fail only the new regressions.

```sh
cp -r build/candidate build/revised
patch --batch -F0 -p1 -d build/revised -i ../evidence/revised/slots.patch.txt
cp -r build/candidate build/red
cp build/revised/tests/test_results.py build/red/tests/test_results.py
make --silent -C build/red test
make --silent -C build/revised test
python3 -IBS build/evidence/fixture.py.txt build/revised candidate
(cd build/revised && python3 -BS -m tools.live --with-native --unprepared)
```

The independent `cli.py` witness (SHA-256 `bcf44b5bac514d8970cbfae327f9b044164e7d4134b181d2085e2e1c6f049c13`) takes each tree path under `python3 -IBS`. Check the child exit, markers, assertion and totals printed by the witness. The two added regressions verify identities and execution order directly. For the property comparison replace the slot declaration with a property returning `self.cleanup` and assign the same callback to `self.cleanup` in setup.

Both interpreters retained all six coroutine fixture outcomes and both original slot controls. The archived 5 return, 10 adapter, 20 replay, 9 command and 23 guard cases also passed on the reconstructed copy. Groups overlap. No packaged build, hosted checks, delivery or game run here.

The async check covers declarations visible at startup. Late replacement by a coroutine, coroutine-returning properties, async callbacks inside FunctionTestCase, arbitrary cleanup functions and custom dispatch are outside it. A skipped callback can still produce a warning and a successful command in unsupported forms. The first proposal's type and wrapper results apply only to that proposal.

SHA-256 after applying this supplement

```
82b64c25e0099f21b853ce8352aa77cb3fc8e1bdc6a3eda5cf7a7d6bccbb20f3  slots.patch.txt
e631e5a32ca04a68f927f19d35d7b103641d654e709175b09764f24fa3f89d51  tools/results.py
bc03a66fa80debb80116bc4e4e582ff325dbbb66032278588ff01883dbaea30a  tests/test_results.py
```
