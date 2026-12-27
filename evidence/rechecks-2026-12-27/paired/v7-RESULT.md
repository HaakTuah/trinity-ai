# Paired runner and frozen v7, 2026-12-27 UTC

Codex local synthetic evidence for #16 and #18. No branch, CI, review,
gameplay, rollback or #6 claim. This is a disposable integration only.

## Exact source

Use #16 b4e52f65143d5ae920364cff91db03074d42e219, the archived paired
overlay, then invalid-progress, then paired-v7.patch. The first two diffs
give the previous paired trial. The last changes only tools/results.py,
tools/live.py and tests/test_results.py. Do not stack standalone patches
or optional moves. I compared v5 and v7 in separate copies of #26
fe04a9a4dcea7472159353ccff6d298c3c0b5aed. The port retains the 12 inputs,
seekable stdout, two addresses and one direct and one paired check per
turn. A fresh three-diff application matched every source byte and passed
413 native checks. No C++ or package source changed.

The standalone fake child rejected stdout in six subcases. Accepting
and checking a seekable stream exposed three missing buffer errors.
Giving the redirected text capture a BytesIO buffer resolved those.
All six original expectations remain. The fixture uses four synthetic
trials. The real combined run selected all 72.

## Results

The untouched #16 native baseline passed 388 C and 10 Python checks.
The earlier overlay plus correction passed 410 native. The v7 port passed
388 C and 25 Python checks. A real prepared run passed 485 including 36
direct trials and 36 automatic pairs. Each address ran 18 of each kind.
There were 32 records. The fault-enabled child without a fault agreed.

Counts are passed/failed/unrun for packaged checks. All negative rows
exited 1 at the CLI. The child checked the exact marker sequence before
each injected stream change or partial exit. Unknown counts retained a
known overall 413/0/0.

| Case | Child | Packaged |
| --- | --- | --- |
| Unprepared or executable moved after compilation | No launch | 0/0/72 |
| Each runtime input changed separately at equal size | No launch | 0/0/72 |
| Deleted or empty stream after 72 completions | 0 | Unknown |
| Stop before opening the second load's first automatic pair | 0 | 54/0/18 |
| Stop after opening that pair | 0 | 54/1/17 |
| Complete stream then child failure | 37 | 72/0/0 |
| Damaged suffix and child failure | 37 | Unknown |
| Invalid byte or excess marker after 72 completions | 0 | Unknown |
| First supported direct record corrupted | SIGABRT | 1/1/70 |
| First supported paired record corrupted | SIGABRT | 37/1/34 |

Exit 37 remained visible both times. With complete markers the CLI still
failed despite 485 passes. With a malformed suffix it reported both
errors. Missing or empty progress preserved 32 output records. Both
partial cases preserved 24. Failed children forwarded no records.

A separate extra Python test sent itself SIGINT after a diagnostic
confirmed 388 C passes. Native totals were 413/1/0 with make exit 2.
Combined totals were 413/1/72 with termination by SIGINT (subprocess
return -2). No packaged child ran. Group interruption was not tested.

**Known false pass.** In four separate make test runs a generator method
failed with or without suppression of DeprecationWarning in setup. An
ordinary adapter returning that generator also failed by default. With
both the adapter and suppression, make exited 0 and credited 26 Python
passes. The generator body never entered. No fix for that case was tried.

## Replay

See PORTABLE.md for original prerequisites. Keep external network denial,
private HOME and TMPDIR, and core dumps disabled throughout. Review source
and cache first. In a trusted checkout place the prepared three-diff
tree under build/paired. Use Python 3.13.5 without optimization and
verified LLVM 18. Run clean.py, interrupt.py and edges.py under build/
from the root with Python -IBS and the same LLVM directory argument as
the original probes. methods.py takes no argument. port.py is optional
for reconstructing the two fixture failures. It requires build/trial
at the previous paired trial, an absent build/paired, local #26 objects
and separate standalone v5 and v7 patch paths as arguments.

The original checked cache and locally built RecompModTool were shared.
Each launched live child was freshly compiled. Only probes in temporary
copies injected faults. The CLI and driver handled real child statuses.
An additional cache control flipped the first byte of each of the three
runtime inputs individually. Scripts and sources are indexed by SHA-256
in SHA256SUMS. No original game files, raw logs or third-party sources
are part of this receipt.
