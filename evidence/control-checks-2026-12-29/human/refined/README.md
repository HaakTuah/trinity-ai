# A legal human seat for #10

29 Dec 2026 · Standalone alternative for #16 at
`b4e52f65143d5ae920364cff91db03074d42e219` on
`835485491f45bdd813a9d2cc4f619340061398f8`. Apply [human.patch.txt](human.patch.txt)
alone with `patch --batch -F0 -p1`. Dry run first and reject offsets.
The first proposal accepted seat 4. The observer rejects that seat before
reading the CPU bit, so silence there cannot establish human coverage.

The replacement checks seats 0–3 before computing a slot offset. Before
entry it also checks the human's actual turn, total and source bytes,
and distinguishes the source from the fixture's chosen destination.
Either individual coordinate may stay the same.

In separate disposable tests change the one human row or its prepared
bytes as follows. Each of the first five changes passed the first proposal
with identical stdout. Each now raises SIGABRT at the named assertion.

| One change per process | Replacement |
| --- | --- |
| Human seat 4 in the shared table | Seat bounds at first direct trial for that human |
| Set only that human's seat to 4 at entry to the automatic comparison at 18 MiB | Seat bounds |
| Prepare turn 0 | Turn range |
| Prepare source space 128 | Source range |
| Prepare source 15/2, equal to the chosen destination | Distinct destination |
| Human seat 3 instead of 0 | Identical stdout |
| Turn 127 of 127, source 15/7 | Identical stdout |

Both valid changes passed both versions. Seat 4 in the earlier test still
addressed allocated synthetic RAM. Repeating the original probes rejected
the board 1 CPU substitution, entire automatic row substitution, shared
table duplication and skipped direct selector at their intended assertions.
Setting unrelated player flag 0x02 still passed.

Used private socket-denied unprivileged Linux processes with empty
environment apart from tool settings and private HOME and TMPDIR, no
credentials or core dumps, umask 077, test assertions on, 420-second
commands and 60-second probe children. Verified all 12 pinned inputs.
CPython 3.13.5, GCC 14.2.0 and LLVM 19.1.7. Both unchanged head and
replacement passed `make test` (388 C and ten Python), then
`LLVM=19 python3 -B -m tools.live` with the same fresh setup. The same
36 direct trials and 36 automatic pairs retained the original fixture
order. Guest stdout SHA-256
`f703ba1445c90a44b8e3ca23dcf1535125f4c1c1b417ed7db30d35d697be5f92`.
Package SHA-256
`cb0bece29ade9fc3a0c86fe1fc38569736c80eff95b4e3e26a40f01c9ff0eade`.
The faults were deliberate. No observer defect or desktop play result follows.
