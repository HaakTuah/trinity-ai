# Combined runner evidence, 2026-12-27

Prepared by Codex. These historical observations for #18 are unintegrated.
They establish no current PR, CI or review result. No party ran. Loading,
console routing and movement remain open under #6.

## Inspecting the texts

The `.txt` suffix wraps inert text only. Preserve LF and spaces. Verify the
SHA-256 values and inspect the diffs against their stated bases.

- `proposal-26-fe04a9a4-v5.patch` is standalone against #26 at
  `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`, based on
  `7709cab3d9f9e52b69f04e328057a76b4b17efde`. It contains v4 and
  the progress fix. This line has nine inputs and direct trials only.
  SHA-256 `1c40d884dd64786718e8edc2666226a5f2d5607bd142957373a8d7cf4e8e0ae7`.
- `overlay-b4e52f65.patch` is a separate experiment against #16 at
  `b4e52f65143d5ae920364cff91db03074d42e219`, based on main at
  `835485491f45bdd813a9d2cc4f619340061398f8`. It combines #26 reporting
  including v4 with #16 runtime verification, seekable output and automatic
  comparisons. It preserves #16's recovery turn after each overlap.
  SHA-256 `148c20c8deab0ccd23c7b2894a38aa543113ecaf7eb63652a8b4edfcbd360c71`.
- `invalid-progress.patch` adds the progress fix and one regression to
  the overlay. SHA-256 `25e2eb96e95888786ab2ad0bedeebf5599a6dd1dc64f578ab7962d8ccadbb9fa`.
- `optional-moves.patch` separately adds six automatic pairs per load and
  their shared registry to the original overlay.
  SHA-256 `b6091df2072834ded227c9e03d18862d662a1fbde7a1cfd7a70747d4effd7a77`.

Never stack the alternatives or mix histories. The overlay contains
`tools/live.py.orig`, a generated backup of the combined pre-v4 driver,
and a licence audit edit listing reporting files. Exclude the backup and
review the audit independently for integration. Workflow and shape map
changes are absent.

## Historical Codex observations

Use a trusted private x86-64 Linux checkout with 4 KiB pages, JIT support,
Python 3.13, GNU Make, C and C++ compilers, GNU patch and LLVM 18.
Review sources and verify all 12 cache inputs first. Keep credentials and
game files out. Disable core dumps. An external network guard is required
even during setup because cache misses can fetch. The historical guard
denied socket creation and connection without isolating files.

The guarded historical run used `make setup`, then
`python3 -B -m tools.live --prepare`, then with LLVM=18 in the environment
`python3 -B -m tools.live --with-native`. The driver rebuilt and verified
the package. Counts are passed/failed/not run.

- Original #26 passed 401 native checks. Applying v4 then the progress fix
  gave 409. Standalone v5 passed an application check only. No prepared
  standalone v5 run was verified.
- The unmodified overlay passed 409 native and 481 combined checks.
  The latter included 388 C, 21 Python, 36 direct and 36 paired checks.
  Each of two loads ran 18 direct and 18 paired checks. The unprepared
  flag and all 24 individual cache faults (missing or equal-length
  corruption) gave 409/0/72 overall.
- Separate probes reused instrumented native executables with the real
  package and reporting path. A corrupt first supported direct or paired
  record gave 1/1/70 or 37/1/34 packaged. Child exit zero before automatic
  execution gave 36/0/36. These negative runs exited 1.
- The progress regression failed first. With that fix the overlay passed
  410 native checks. A malformed suffix gave unknown packaged totals and
  known overall 410/0/0, exit 1. Paired corruption still gave 37/1/34.
- Extra pairs exceeded the old registry and wrongly reported 72 unrun.
  The moves alternative passed 493 checks including 84 packaged. A corrupt
  final record gave 83/1/0 packaged and blocked execution gave 0/0/84.
  Both failed the command.

## Limits

This set lacks the cache, fault injectors, modified executables and original
run receipts. No rollback or identity guard was demonstrated. A fixture can
override v4's warning filter and hide an unexecuted generator. By inspection,
lost or empty progress after launch still counts as all unrun. Later prepared
Python probes and a full prepared run with the fix remain unverified.

Next, distinguish proven prelaunch failure, lost or empty markers after
launch, a partial second load and failure after a full stream.
