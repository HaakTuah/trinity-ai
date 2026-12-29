# #18 and #26 · Standalone fixture correction

29 December 2026. Apply [this single patch](typed-v9.patch.txt) to standalone **typed v9**. It includes all fixture and slot changes. Keep the earlier proposals separate. No change to the packaged driver.

Using the [archive instructions](https://github.com/HaakTuah/trinity-ai/tree/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27), restore standalone v9 at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` and apply its type supplement in a fresh `build/typed`. Keep the private offline setup and enabled assertions. With this folder at `build/evidence/final`, run each test command with each Python first on PATH.

```sh
cp -r build/typed build/final
patch --batch -F0 -p1 -d build/final -i ../evidence/final/typed-v9.patch.txt
make --silent -C build/final test
(cd build/final && python3 -BS -m tools.live --with-native --unprepared)
```

The last command must fail. Both CPython 3.12.14 and 3.13.5 gave 419/0/0, exit 0 for native checks (388 C and 31 Python) and 419/0/36, exit 1 for the unprepared run. Triples mean passed, failed and unrun.

The preceding slot correction missed async `partialmethod` declarations on 3.12. Either misplaced hook gave 389/0/0 and exit 0 with a warning, body entered, hook never entered. On 3.13 both gave 388/1/0 and exit 1. Adding only the new regression to that revision gave 418/1/0 and make exit 2 on 3.12, 419/0/0 and exit 0 on 3.13.

The final check inspects the declared function. On both interpreters, either misplaced hook gave 388/1/0 and exit 1 without a warning. The body ran only for teardown. The two synchronous controls ran in order. The independent `partial.py` witness takes the tree path with `python3 -IBS`. Its child status, markers and totals establish the result.

Fresh replay retained all six direct async comparisons. Static and class coroutine hooks were rejected. Setup-initialized teardown slots and properties ran their cleanups. The repeated slot case entered the original twice, exposed its second assertion and returned 389/1/0, exit 1. The archived return, adapter, slot, command, guard and synthetic interruption comparisons passed. These groups overlap.

Scope is limited to the tested declarations visible at test start. Late coroutine assignments and async FunctionTestCase callbacks can still pass without running. No claim for arbitrary descriptors, wrappers or cleanup dispatch. No real packaged run, hosted job or integration here.

SHA-256

```
63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb  typed-v9.patch.txt
e7ff68a6a1de8cb87a14150f395aec89bf8ca4656c07e2d574c8dfd3340778ed  tools/results.py
5d54e55f3a33b06ae2fb4949085ec627c267b136fbc8794f2671581cac053952  tests/test_results.py
```
