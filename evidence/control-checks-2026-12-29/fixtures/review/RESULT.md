# #18 and #26 · Standalone teardown experiment

29 December 2026. A small local change rejected both false passes on CPython 3.12.14 and 3.13.5. It checks setup before the test and teardown in the existing method wrappers’ `finally` blocks, after setup can assign a callback. It inspects bound standard descriptors and uses the existing temporary instance binding. It leaves the standard library, warning filters and test files unchanged.

| Synthetic command | Reference | Experiment |
| --- | --- | --- |
| Late async teardown or standard FunctionTestCase async callback, each separately | Body only, warning, 389/0/0, exit 0 | Body only, remedy, 388/1/0, exit 1 |
| Synchronous callback, overridden teardown ignoring its optional async callback, or setup-backed property | Body then sync, 389/0/0, exit 0 | Same |
| Valid isolated async teardown | Body then async, 389/0/0, exit 0 | Same |
| Isolated async teardown with deliberate assertion | Body then async, assertion, 388/1/0, exit 1 | Same |
| Full native suite | 419/0/0, exit 0 | Same |

Counts are passed, failed and unrun. Rejection prevents a false pass. **Neither rejected callback ran its assertion.** The isolated failing control did. The property was read once. The full suite covers setup-initialized slots and repeated slotted methods. Separate repeated-slot and misplaced partialmethod probes retained their expected failures on both interpreters.

## Replay

Start from `fe04a9a4`. Under the private offline procedure in the reference review, restore standalone typed v9 from `19cf1662` and apply only `typed-v9.patch.txt` (SHA-256 `63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb`) to make `build/final`. The reference driver hash starts with `e7ff68a6`. Use a fresh destination.

```sh
cp -r build/final build/replay
patch --batch -F0 -p1 -d build/replay -i ../review/experiment.patch.txt
```

Repeat these commands with each interpreter first on PATH, assertions on and socket creation blocked.

```sh
python3 -IBS build/review/dispatch.py.txt build/final before
python3 -IBS build/review/dispatch.py.txt build/replay after
make --silent -C build/final test
make --silent -C build/replay test
```

## Limits

FunctionTestCase discards its callback’s return before the public hook returns. This experiment relies on its private instance fields `_setUpFunc` and `_tearDownFunc`, like the existing `_testFunc` handling. Recheck those names on interpreter upgrades. A public-hook-only check cannot see the discarded return. The check recognizes coroutine functions visible at the two inspection points. It cannot establish execution for arbitrary wrappers, properties returning coroutines, cleanups or a later replacement inside asyncTearDown. Local synthetic evidence only. No integration or delivery.

```
530f929459703a6274d1d08b54267a0b82319c94ff4f902bdad5307d265622be  dispatch.py.txt
367f6b975dafb775e832b906ba1efdf7d9477a5155152a29fcfbb4857a7b73cb  experiment.patch.txt
721783b44c0459f35ec8148f3c18aef4e182fb2da38ea00d98bb324b61f20401  build/replay/tools/results.py
```
