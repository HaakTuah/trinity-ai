# #18 and #26 · Restore the teardown guard before setup cleans up

29 December 2026. The first experiment undid its late binding at `stopTest`, after unittest had removed setup’s temporary override. That reinstated the coroutine for the second invocation. The revision registers the late guard’s own `ExitStack.close` with `addCleanup`. Last in, first out removes this guard before cleanup from setup. The existing outer stack also owns the child stack as a fallback. Closing a drained stack has no callbacks left to run.

## Repeated case

Both CPython 3.12.14 and 3.13.5 ran the same case twice. Only the first setup used `self.enterContext(patch.object(self, "tearDown", late))`. Each row shows passed, failed and unrun counts from the real native command, with 388 C assertions. The witness checks child exits, counts, warnings, remedies and ordered markers.

| Driver | Second setup saw late override | Ordinary teardown calls | Totals | Exit |
| --- | --- | --- | --- | --- |
| Reference | No | 1 | 390/0/0 | 0 |
| First experiment | Yes | 0 | 388/2/0 | 1 |
| Revision | No | 1 | 389/1/0 | 1 |

The reference warned and passed. The revision rejected the first hook without executing it. Both bodies ran. A successful witness requires the deliberately failing command to exit 1.

Both interpreters passed all 419 native checks on the revision. The seven dispatch cases retained their expected results. Both false passes became 388/1/0, exit 1 without a warning. Only the valid isolated async hooks entered their coroutine bodies. The separate repeated-slot and partialmethod checks also kept their expected failures.

## Replay

Use the offline setup and `build/final` reference described in [the first experiment](../review/RESULT.md), including fixture patch SHA-256 `63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb`. Apply each alternative to a separate fresh copy.

```sh
cp -r build/final build/experiment
patch --batch -F0 -p1 -d build/experiment -i ../review/experiment.patch.txt
cp -r build/final build/refined-tree
patch --batch -F0 -p1 -d build/refined-tree -i ../refined/typed-v9-fixture.patch.txt
```

Run with each interpreter first on PATH, assertions enabled, sockets denied.

```sh
python3 -IBS build/refined/repeat.py.txt build/final build/experiment build/refined-tree
python3 -IBS build/review/dispatch.py.txt build/refined-tree after
make --silent -C build/refined-tree test
```

The repeated-case witness adds assertions to the independent reproducer. The revision relies on standard unittest cleanup order and the same private FunctionTestCase callback fields as the first experiment. Its detection limits still apply, including changes during asyncTearDown. Local synthetic evidence only. No package, hosted checks or integration.

SHA-256

```
01a4802aaf5a3970e449bec56b17dacf8c92bb4a9204caf130398635e1e56168  build/refined/repeat.py.txt
89366bff50cd5fc6e575f4454e798152f6f10ff6fcd9a991ffae870fdcbac4b7  build/refined/typed-v9-fixture.patch.txt
249beda9dc01be6f1a12edb04d31ed6ee55b548d1e24210f3ad54461b38035d9  build/refined-tree/tools/results.py
```
