# Human control on #16 with the revised standalone patch

29 December 2026 · #10 · Independent synthetic verification

Head `b4e52f65143d5ae920364cff91db03074d42e219` on
`835485491f45bdd813a9d2cc4f619340061398f8`. Applied only the revised
`human.patch.txt`, SHA-256
`d53e7d0ca52a90f068aa6ee433cce4b5e58c8f0da6641f6e92ce1e0df73d75c5`,
to a fresh copy from that head, with zero fuzz or offsets.

Seat 4 now fails before the player offset is computed. The head and
first proposal had accepted that shared row. Seat 3 still works.

| Change in an isolated test copy | Revised result |
| --- | --- |
| Human seat 4 in the table, or only at automatic comparison entry at 18 MiB | Both failed the seat range |
| Human turn 0, space 128, or source 15/2 matching the chosen exit | Failed turn range, source range and distinct destination respectively |
| Human seat 3, or turn 127 of 127 with source 15/7 | Both passed with identical output |
| Replace shared human with board 1 CPU | Failed `humans == 1` |
| Prepare board 1 CPU for the automatic human, skip the direct selector, or supply the whole board 1 CPU row to the automatic comparison | Failed board match, `selections == 1` and `human_pairs == 1` respectively |
| Set unrelated flag 0x02 | Passed with identical guest output |

Ran the first four rows through the full unmodified driver, each change
separately. Every rejection returned driver status 1 with a child SIGABRT
at the stated assertion. The last two rows used the original probe with
only the LLVM 18 package digest substituted. Its child failures likewise
required SIGABRT and the expected predicate. Assertions were unchanged.

The seat range matches `src/observer.c:37`. The unsigned turn and source
bytes satisfy the observer's signed-byte limits. The coordinate comparison
permits either coordinate to remain unchanged. In the revised tests,
`live.cpp:122` and `automatic.hpp:87` check prepared memory before direct
entry and before each guest execution. The destination here is the one
predicted by the fixture. The direct selector count proves invocation
separately from result reads. It does not independently verify every
direct callback or the final direct write. No game ran.

Rechecked 12 cached inputs offline. Debian LLVM 18.1.8, GCC 14.2.0 and
CPython 3.13.5. Private directories, clean environment, assertions on,
core dumps off and bounded runs. Both head and revision passed 388 C
and 10 Python checks, 36 direct trials and 36 automatic pairs. All prior
assertions and 18 distinct rows in order remain, including recovery
after each overlap. Both clean runs produced identical bytes.

| Receipt | SHA-256 |
| --- | --- |
| LLVM 18 package, 3,704 bytes | `0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10` |
| Driver output, 3,414 bytes | `0582f9224631fff2370d808a981b2e60122ddaeff97060eaad56b6c6a08c6bff` |
| Guest output, 2,830 bytes and 32 records | `f703ba1445c90a44b8e3ca23dcf1535125f4c1c1b417ed7db30d35d697be5f92` |
| Adapted probe | `b206a13e39eeb19a5402106135d9613217ee2a17df8148bdce2e9b21ad8589ca` |
