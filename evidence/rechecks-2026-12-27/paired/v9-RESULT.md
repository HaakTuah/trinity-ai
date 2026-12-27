# Paired v7 to v9, 2026-12-27 UTC

Prepared by Codex for #16 and #18. Offline synthetic evidence on CPython
3.13.5 and LLVM 18. No hosted build, gameplay or branch integration.

## Measured

The standalone v7-to-v9 change also applies verbatim to paired v7.
Only tools/results.py and tests/test_results.py changed. Reapplying
paired-v7-v9.patch to a fresh paired v7 copy reproduced all 28 source
files byte for byte, preserving the paired driver and C++ fixture.

- Native checks passed 413 on paired v7 and 415 on paired v9. V9 adds
  two Python methods. A freshly compiled v9 paired child without fault
  injection passed all 487 checks with exit 0. Counts were 388 C, 27
  Python, 36 direct and 36 automatic. Each load ran 18 of each kind.
  The CLI emitted 32 synthetic records and the package hash matched.
- Four extra methods ran one at a time through make test on each draft.
  A generator method and a normal adapter returning a generator each
  ran with and without suppression of DeprecationWarning in setUp.
  No generator body ran. V7 falsely credited the suppressed adapter as
  a pass (26/0/0 Python, exit 0). The other three had 25/1/0, exit 2.
  V9 checked the actual return and reported 27/1/0, exit 2 in all four.
  Counts are passed/failed/unrun.
- On v9 an extra Python method sent itself SIGINT after a scratch
  diagnostic confirmed 388 C passes. Python retained 27/1/0. Overall
  was 415/1/0 on make test (exit 2) and 415/1/72 on --with-native
  (subprocess return -2). No packaged child ran. Group SIGINT untested.
- On both drafts a fake child wrote five bytes including NUL and
  non-UTF-8 to the seekable stream. The three zero exits forwarded
  them exactly through stdout.buffer despite progress faults. Both
  status-23 exits withheld them. A launch failure forwarded nothing.
  The fixture still checks every original failure. Output alone cannot
  prove success.

V9 rejects even valid methods when a slot or descriptor prevents return
verification. A valid shorter progress prefix cannot distinguish an
early stop from lost trailing evidence. Incomplete progress still fails.
Unchanged v7 child fault injections were not repeated.

## Replay

Verify the SHA-256 list. Preserve spaces and LF when unwrapping .txt.
Use the earlier PORTABLE.md prerequisites throughout, including external
network denial before setup, private HOME and TMPDIR, no core dumps,
4 KiB pages and a trusted pinned twelve-input cache. Prepare build/trial
from #16 b4e52f65143d5ae920364cff91db03074d42e219 with just the overlay
then invalid-progress. Use patch strip level 1 with zero fuzz. I checked
the inputs and LLVM files locally, built RecompModTool once and copied
that preparation between trials.

From the outer checkout place these probes under build/ with build/tmp
available. Run each with python3 -IBS. Give port.py three patch paths
in order, paired-v7, standalone v7 and standalone v9. It requires local
#26 fe04a9a4dcea7472159353ccff6d298c3c0b5aed and an absent build/paired.
It compares standalone patches in separate trees and produces paired v7
in build/trial and paired v9 in build/paired. Keep the archived supplement
separate and compare its hash with the generated one. Alternatively
apply paired-v7 to build/trial, copy that prepared tree to build/paired,
and apply paired-v7-v9 only there. Never stack full standalone patches
or optional moves. Run methods.py and buffer.py without arguments.
Give clean.py and interrupt.py the LLVM directory from PORTABLE.md.
The clean probe runs python3 -B -m tools.live --with-native.
