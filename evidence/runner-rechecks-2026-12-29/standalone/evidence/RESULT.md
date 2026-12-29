# #18 and #26 · Synchronous unittest hooks can discard coroutines

29 December 2026 · Disposable standalone experiment on `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. The proposal applies **after v9 and its type supplement**. No hosted run, integration, packaging or play.

CPython 3.12.14 and 3.13.5 agreed throughout. Even `IsolatedAsyncioTestCase` calls `setUp` and `tearDown` synchronously. With either hook declared using `async def`, its failing assertion never ran. The typed runner printed a runtime warning and returned success. The proposal rejects these declarations when unittest invokes the hook. It keeps the method guard and scopes replacements with the standard library's `patch.object`, including ordinary slots. Other data descriptors stay unverified.

Each focused command ran 388 C checks and one Python method through `python -BS -m tools.results`. **P** means Python 1/0/0, overall 389/0/0, exit 0. **F** means Python 0/1/0, overall 388/1/0, exit 1. Triples are passed, failed and unrun. Body and hook markers show entry independently of the totals.

| Coroutine hook or method | Typed v9 | Proposal |
| --- | --- | --- |
| setUp, failing assertion | P, body only, warning | F, neither entered |
| tearDown, failing assertion | P, body only, warning | F, body only |
| asyncSetUp, failing assertion | F, hook only | F, hook only |
| asyncSetUp, passing assertion | P, hook then body | P, hook then body |
| asyncTearDown, failing assertion | F, body then hook | F, body then hook |
| asyncTearDown, passing assertion | P, body then hook | P, body then hook |
| Ordinary slotted runTest | F, entered | P, entered |
| Generator slotted runTest | F, never entered | F, never entered |

The corrected commands for the misnamed hooks named the remedy, with no coroutine warning. For the four correctly named controls, only a failing assertion caused failure. This establishes the tested instance hooks. The check looks for coroutine functions at test start. It cannot establish execution of arbitrary wrappers returning awaitables, generator fixtures, class or module hooks, cleanup callbacks or custom dispatch.

## Recovery

Follow the [archive guide](https://github.com/HaakTuah/trinity-ai/tree/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27) for standalone v9 and a separate typed copy. Verified its listed SHA-256 for SHA256SUMS and all 77 files, plus the 22 standalone inputs. Keep each private Linux copy under the checkout's ignored build directory. Use a clean offline environment, private HOME and TMPDIR, umask 077, disabled core dumps, bounded processes and assertions enabled. Inspect inert text before use.

Place this folder in `build/evidence`. With typed v9 at `build/typed`, use a fresh destination. Run once with each Python first on PATH.

```sh
cp -r build/typed build/candidate
patch --batch -F0 -p1 -d build/candidate -i ../evidence/fixtures.patch.txt
make --silent -C build/candidate test
python3 -IBS build/evidence/fixture.py.txt build/typed typed
python3 -IBS build/evidence/fixture.py.txt build/candidate candidate
(cd build/candidate && python3 -BS -m tools.live --with-native --unprepared)
```

The last command must return 1 with 416/0/36 overall. For the two slot rows run the archived `reader/binding_witness.py.txt` under `python3 -IBS` with each tree. Check both printed rows. Candidate also passed both reader return and adapter witnesses (5 and 10 cases), `replay.py --check` (20 synthetic child and interruption cases), `check_methods.py --check` (9 commands), and `guard_cases.py` (23 checks) as in the standalone recipe. These groups overlap.

Full `make test` totals on both interpreters were 401/0/0 on the PR, 414/0/0 on v9 and typed v9, each exit 0. Copying only the two added tests onto typed v9 gave 414/2/0, exit 2. Applying the full patch to a fresh typed copy reproduced the candidate sources and 416/0/0, exit 0 (388 C, 28 Python). No change to tools/live.py. The earlier type and project check receipts do not cover this proposal. Pyright and the locked project checks were unavailable here.

Recovered source SHA-256

```
1960df63d68bc41ccae4f3c32774c5fc080023a8a90256c4296e69c515c35c24  tools/results.py
caa521f4ae442b2a3c796e7cd296f8a0f0bdc438c64882651bd41aaaf567d144  tests/test_results.py
```
