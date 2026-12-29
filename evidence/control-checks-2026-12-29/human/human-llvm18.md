# Independent human-control check for #10 and #16

29 December 2026. Reviewed `b4e52f65143d5ae920364cff91db03074d42e219`
on `835485491f45bdd813a9d2cc4f619340061398f8` and separately that same
head with only `human.patch.txt` (SHA-256
`5bfd55e55cd0f631b5a6b48190e636044aa63693b1b62f687d9be9346e08e0c9`).
The head has the original human control. Four independent changes that
remove coverage still pass on that head with byte-identical output.

| Single change | Head | Standalone proposal |
| --- | --- | --- |
| Prepare board 1 CPU for the automatic human at 18 MiB in both halves | Pass | Board mismatch in plain half |
| Omit the direct human selector at both loads | Pass | `selections == 1` fails |
| Supply board 1 CPU instead of the automatic human row at 18 MiB | Pass | `human_pairs == 1` fails |
| Replace the shared human literal with its board 1 CPU neighbor | Pass | `humans == 1` fails |
| Set the human's unrelated 0x02 flag in both halves at 18 MiB | Pass | Pass |

Each rejection was SIGABRT at the intended assertion. The shared-row
case ran through the complete driver, which returned 1. Counting selector
callbacks separately matters because a human makes zero result reads.
The actor check catches disagreement with the row. The two counts catch
a missing human even when the replacement agrees with prepared memory.
All prior assertions and the 18 distinct rows in their original order
remain, including both immediate recovery turns and duplicate returns.

## One limit

In a separate copy, changing only the shared human seat from 0 to 4 in
`tests/live.cpp:63` produced exit 0 and identical full output in both
versions. The synthetic player bytes lie within the 8 MiB mapping.
The proposed `tests/live.cpp:95–101` checks agreement with the supplied
seat. It does not check that the seat is 0–3. `src/observer.c:37` rejects
4 before checking the CPU bit. This case cannot establish human silence.
Limit the claim to the tested substitutions. A broader claim would need
a valid seat check before preparing player bytes. No observer defect or
real play result follows. Desktop verification remains open under #6.
Job: unforeseen

## Reproduction and receipts

- x86-64 Linux, GCC 14.2.0, Python 3.13.5, Debian Clang and LLD 18.1.8.
  Verified all 12 cached inputs locally. Fresh `make setup` supplied the
  packager. The patch applied with zero fuzz or offsets. Runs used
  private directories, a clean environment, network restrictions,
  time limits, assertions enabled and core dumps disabled.
- The initial disposable copy omitted the licence audit required by
  `test_symbol_sources`. Restored the unchanged checks from the same
  head and reran. Both complete `make test` runs passed 388 C and
  10 Python checks with zero failures and zero skips.
- Both `LLVM=18 python3 -B -m tools.live` runs passed 36 direct trials
  and 36 automatic pairs. Verified all four sets of eight records by
  seat, arrow and destination. The driver outputs matched byte for byte.
- In disposable copies only, replaced the single LLVM 19 package digest
  in `probe.py.txt` with the LLVM 18 package digest below. Ran the
  supplied before and after modes with LLVM 18. For each separate
  shared-table variant reran the complete driver on each version.

| SHA-256 input | Digest |
| --- | --- |
| Original probe | `990eff9953fcc60674ad17f1b6df9944a4e453caa904ccb45da50cb67c8facfa` |
| LLVM 18 probe | `b206a13e39eeb19a5402106135d9613217ee2a17df8148bdce2e9b21ad8589ca` |
| LLVM 18 package, 3,704 bytes | `0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10` |
| Complete driver output, 3,414 bytes | `0582f9224631fff2370d808a981b2e60122ddaeff97060eaad56b6c6a08c6bff` |
| Guest output from hook resolution, 2,830 bytes | `f703ba1445c90a44b8e3ca23dcf1535125f4c1c1b417ed7db30d35d697be5f92` |
