# Independent runner evidence for PR 26

27 December 2026 UTC · Codex · Local synthetic tests at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. No hosted review, approval or gameplay.

Each full proposal from v6 through v9 produced the same three files as v5 plus its matching delta. The original passed 388 C assertions and 13 Python methods. V9 passed 388 and 26. The separate replay uses the real C suite, two synthetic Python methods and a substitute packaged child. All 20 v9 replay checks held.

## False passes

On CPython 3.12.14 and 3.13.5 a body marker distinguished entry from a successful exit. The ordinary pass and deliberate assertion failure both entered and gave the expected exit.

| Revision | Unexecuted generator credited as a pass |
| --- | --- |
| Original | Plain test method |
| v6 | Forwarding `run` override or scoped warning suppression |
| v7 | Suppression combined with a returning adapter or decorator |
| v8 | Method stored in a `runTest` slot |
| v9 | None of those examples |

V9 also **rejects an ordinary slotted method after it runs** when it cannot verify the return. A mixed suite continued, restored instance bindings and correctly handled an awaited method, a skip and an expected failure. This evidence covers the tested forms of unittest dispatch.

## Incomplete evidence

- The original lost totals on Python SIGINT and hid child exit 23 behind damaged markers. V9 retained the completed C counts and stopped before launch. Python discovery remained unknown on interrupt. Interrupting method two gave 1 passed and 1 failed. Interrupted teardown retained two passes. All signal cases exited nonzero.
- V9 distinguished failed launch from missing, empty, unreadable and malformed progress. It surfaced exit 23 even with damaged progress. Complete markers with exit 23 still failed the command.
- A valid prefix describes surviving markers. A synthetic child completing 18 trials and another completing 36 then truncating the stream to 36 bytes both yielded 18/0/18. At 37 bytes both yielded 18/1/17. All four commands failed. Triples mean passed, failed and unrun.
- Missing, malformed, invalid UTF-8 and directory turn lists all failed. Each preserved 388 C passes and 24 Python passes with two failures because two tests share that list. Packaged totals were unavailable. Selection checks line structure. A correctly delimited row with an invalid identifier counted as two trials but failed C++ syntax checking.

## Repeating the probes

Use a trusted disposable Linux checkout, private `build/`, a clean offline environment and enabled assertions. Use Make, GCC and G++. After inspecting the text, restore the script names in a scratch copy. Run `python3 -IBS SCRIPT TREE` from the checkout root with one patched source tree. Add `--check` for `replay.py`. The three witness scripts signal mismatches by exit 1. For the slot witness, read both outcomes. It checks for false passes. The prefix and selection probes print comparisons for inspection.

The project startup, role, security, test and live guidance informed this check. No other agents were started. This check did not run a real packaged child, test group-wide interrupts or verify hosted sources.

## SHA-256

```
1c40d884dd64786718e8edc2666226a5f2d5607bd142957373a8d7cf4e8e0ae7  proposal-26-fe04a9a4-v5.patch
741039f65f5646f4e45581d4ac96f4f6dcc6b44a39cde9d579720c51dc1dd2b9  proposal-26-fe04a9a4-v6.patch
e2a395cb6499b5569fb7f2af61d92311e29ff5635a131d9eb31464c674be37d5  proposal-26-fe04a9a4-v7.patch
0f8b24a507d0a235380439dcf21a8dd40cff054478491678672043dba554cb6e  proposal-26-fe04a9a4-v8.patch
3be1e25826275e323fe3bdb6215ceee352bcb5681a0d98991e5bdb4c61bde778  proposal-26-fe04a9a4-v9.patch
703a474dad199c00c83be3dd28c3e937ae2959ba2852bc1571a036f07a2c96ba  delta-26-v5-v9.patch
7c92df1c88319dbd2f4f44f5b8b8fae98ab0cbe0dff9be57ee88befb27c3b0b8  replay.py
a68c9c2ac6f608f149084f5232b9cf197a6c5d0ea730a5e185a9b5d347a4bbb6  return_witness.py
9ebfea116d09f70eef170c2bae65d207710ff8e2ca941b6cbd3eadb0368e80bb  adapter_witness.py
02c71ccf4b550ac09bc00f84b6b3d8e81210b61008d188e337930b915b33ce4e  binding_witness.py
48bbe4d84fdd4318b5fbd5464dae34198c28b54f52897287fdc211a28f648e5e  prefix_probe.py
573207bb5afc006a5f22ffe960efed9982530f652002f2ce2a10df30485d7746  select_check.py
```
