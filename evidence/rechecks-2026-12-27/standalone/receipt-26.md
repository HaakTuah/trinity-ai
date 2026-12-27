# Standalone #26 offline runner

The recommended local draft is v9 at base `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. Its plain-text patch updates only `tools/live.py`, `tools/results.py` and `tests/test_results.py`. The full patch and the v5-to-v9 delta reproduce the same bytes. No #16 overlay, game assets, live play or hosted run was used.

| SHA-256 | Artifact |
| --- | --- |
| `1c40d884dd64786718e8edc2666226a5f2d5607bd142957373a8d7cf4e8e0ae7` | v5 input |
| `3be1e25826275e323fe3bdb6215ceee352bcb5681a0d98991e5bdb4c61bde778` | proposal-26-fe04a9a4-v9.patch |
| `703a474dad199c00c83be3dd28c3e937ae2959ba2852bc1571a036f07a2c96ba` | delta-26-v5-v9.patch |
| `0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10` | LLVM 18 package from nine verified local inputs |
| `8a2a6cae23501abbc7cac9a78ea593657a2efb9b0864ce69d9090043b0077a22` | unmodified tests/live.cpp |

## Measured outcomes

Counts are passed / failed / unrun. Each v9 row retained 388 C checks and 26 Python methods. The first eight rows used the real driver with deliberate faults in a scratch C++ child or its launch. Two full builds from independent scratch directories reproduced these results. Both the instrumented control with no fault and the unmodified driver with a fresh compile passed all 450 checks and emitted 16 synthetic records.

| Packaged condition | Child exit | v9 packaged | v9 overall | Driver exit |
| --- | ---: | --- | --- | ---: |
| Executable missing before launch | none | 0/0/36 | 414/0/36 | 1 |
| All trials completed, progress removed | 0 | unknown | 414/0/0 known | 1 |
| All trials completed, progress emptied | 0 | unknown | 414/0/0 known | 1 |
| First 18 pairs only | 0 | 18/0/18 | 432/0/18 | 1 |
| First 18 pairs plus a start | 0 | 18/1/17 | 432/1/17 | 1 |
| 19 pairs plus a start | 23 | 19/1/16 | 433/1/16 | 1 |
| All 36 pairs followed by child failure | 23 | 36/0/0 | 450/0/0 | 1 |
| All 36 pairs plus invalid marker and child failure | 23 | unknown | 414/0/0 known | 1 |
| Complete control | 0 | 36/0/0 | 450/0/0 | 0 |

V5 called both lost streams 0/0/36 after the child had completed both loads. A malformed stream hid status 23. V9 reports both faults, and a nonzero child always fails the driver even when every marker is present.

On CPython 3.12.14 and 3.13.5 the portable replay passed all 20 checks per interpreter. It uses a synthetic child, two discovered Python methods and real C assertions. A SIGINT during discovery, method two or class teardown returned −2 on both entry points, with C 388/0/0 and Python unknown, 1/1/0 or 2/0/0 respectively. Packaged checks stayed 0/0/36 before launch. V5 printed no counts for all six interrupts.

Each absent, non-UTF-8 or structurally malformed turn list retained 388/0/0 C and 24/2/0 Python, with unknown packaged counts and exit 1. Two inherited tests also read the list. The independent one-method control retained 389/0/0 known. A valid list and explicit preparation failure reported 414/0/36 and exit 1.

## Regression evidence and limits

- `make test` passed 401 on the base, then 409, 411, 412, 413 and 414 on v5 through v9. The 17 final result tests across those five drafts gave eight failures plus one error, five failures, two failures, one failure and zero respectively on both interpreters. These are diagnostic subtest counts.
- V6 repaired progress and interrupted counts. V7 rejected ordinary generator wrappers, but a wrapper returning a generator under suppressed warnings could still pass. V8 checked the actual return and restored per-instance bindings. V9 also refuses a pass when a slot or descriptor wins over that binding. This rejects even a valid slotted method if its return cannot be checked. Other cases continue. No stdlib class or global warning policy changes.
- Nine additional CLI cases and 23 binding and outcome checks passed per interpreter. The suite exercises ordinary unittest methods, function tests and isolated async methods. Custom runners that bypass unittest callbacks remain outside this evidence.
- Trustworthy totals rely on the surviving marker stream. A valid shorter prefix is indistinguishable from an identically truncated complete stream. Incomplete marker sequences fail the command. Turn-list checks validate the row structure only.
- The results describe synthetic local checks only. See `replay-26.md` for exact commands and `receipt-26.sha256` for the file inventory.
