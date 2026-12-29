# Which tests ran, and did the command succeed?

29 December 2026 · Synthetic evidence for #18 and #26

**Use separate copies.** Neither proposal has been applied to a delivery branch.
Each adds one patch to a different typed v9 experiment. No combined result or
approval follows. The old drafts below are included to reproduce failures.

| Starting point | Proposed check | Independent result |
| --- | --- | --- |
| [Standalone #26](https://github.com/HaakTuah/trinity-ai/commit/fe04a9a4dcea7472159353ccff6d298c3c0b5aed) with standalone v9 and types | [Fixture declarations and restoration](standalone/evidence/final/RESULT.md) | [419 native passes](standalone/review/FINAL.md) on both Python versions. [455 with direct trials](standalone/prepared/RESULT.md) on LLVM 19. |
| [#16](https://github.com/HaakTuah/trinity-ai/commit/b4e52f65143d5ae920364cff91db03074d42e219) with paired v9 and types | [Child status and interrupts](paired/revised/README.md) | [487 passes](paired/verified/README.md) on LLVM 18. A final exit of 23 failed the command despite those totals. |

## What failed

- The [first fixture proposal](standalone/evidence/RESULT.md) could turn a
  [failing second invocation](standalone/review/INDEPENDENT.md) into a pass.
  The [slot correction](standalone/evidence/revised/RESULT.md) exposed that
  assertion but missed [a partial method](standalone/review/FOLLOWUP.md)
  on Python 3.12. The final proposal covers the tested declarations at test
  start. A callback assigned during setup or supplied to FunctionTestCase can
  still escape this check.
- With the final standalone proposal, a bad Python teardown and a failed guest
  trial together gave 444 passes, two failures and ten unrun. Fixing either
  alone still failed. Repairing both passed 456 including the extra method.
- The [first paired proposal](paired/proposal/README.md) handled a foreground
  interrupt, but [independent checks](paired/review/README.md) exposed lost
  child status and missed cleanup. The revision refuses a nondefault SIGCHLD
  disposition at suite entry. It does not resolve arbitrary signal timing,
  a separate reaper or an ambiguous shortened progress file. The standalone
  fixture proposal has no such signal guard.
- [Paired input calls](paired/inputs/README.md) were checked on typed v9
  **before** the child-status change. Use the [source inventory](https://github.com/HaakTuah/trinity-ai/blob/5396e4d57538d910e13d9ddf90a8b86da547db9b/evidence/rechecks-2026-12-29/inventory/sources.txt)
  and the [original input digests](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/paired/inputs.sha256.txt).
  [Map and path checks](paired/MAP.md) used the revised paired sources.
  Local checks leave hosted execution unverified.

## Restore a clean copy

1. Compare the digest of [SHA256SUMS](SHA256SUMS) with the [handover](https://github.com/HaakTuah/trinity-ai/issues/1).
   Run `sha256sum -c SHA256SUMS` here. It covers the nested lists too. Inspect
   all text. Follow the [typed v9 recipes](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/README.md)
   and verify those earlier inventories. Leave out optional moves.
2. Use a disposable unprivileged Linux checkout, no credentials, verified inputs,
   no inherited connections, private HOME and TMPDIR, trusted PATH, umask 077,
   core dumps off, assertions on, external network denial and bounded supervision.
   Use each signal probe only in its own fresh session as documented. The
   [local guard](standalone/review/guard.py.txt) is the independent reader's
   additional Linux process filter. See [the isolation notes](standalone/review/FINAL.md#local-checks-and-offline-procedure)
   before use. It is separate from the historical guard and hosted shell.
3. For standalone, put the contents of `standalone/evidence/` in
   `build/evidence/`. Apply only `final/typed-v9.patch.txt` to the typed copy.
   In `build/review/` drop the last `.txt` from copies of `cli.py.txt`
   and `partial.py.txt` for those receipts. Keep `direct.py.txt` as named.
   Check the printed entries, totals and child status as well as probe status.
4. For paired, follow [the revised recipe](paired/revised/README.md#repeat).
   Apply only `paired-revised.patch.txt` to the typed paired copy. Make a
   private `build/tmp` before using the Make probe. The probes in
   `paired/review/` expect failures on the earlier proposal. Their revised
   counterparts expect the corrections.
5. For [local selection](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/shape/SELECTION.md)
   use a clean #16 checkout. Put a verified copy of its locked `core/`,
   `map-header.json` and [selection.mjs](paired/selection.mjs.txt) in
   `build/`. In `build/paired/` stage exactly the 14 revised files under
   `tests/` and `tools/`. Exclude the overlay's `tools/live.py.orig`,
   caches and build products. Verify the inventory digest in [MAP.md](paired/MAP.md).
   Run `node build/selection.mjs header` under the documented guard.
6. The [survey](paired/survey.mjs.txt) reads the working tree. Use a separate
   disposable #16 checkout with only the [nine project files](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/shape/PAIRED.md#replay)
   overlaid, three of them updated to the digests in MAP.md. Put the same
   header map in `build/map-header.json`. Run the survey from the checkout
   root as in that guide with the supplied script. Keep the original locked
   modules, local Node and guard for both steps. No workflow is executed.

These checks use invented turns. They establish no desktop loading, actual
play, rollback, speed or strength. Keep #6 and all delivery gates open.

---
_Generated by [Codex](https://openai.com/codex/)_
