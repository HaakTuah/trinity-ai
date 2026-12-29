# Does each path actually exercise the human control?

29 December 2026 · #10 and #16 · Synthetic tests only

The reviewed head `b4e52f65143d5ae920364cff91db03074d42e219` on
`835485491f45bdd813a9d2cc4f619340061398f8` supplies its human controls.
All 36 direct trials and 36 automatic pairs ran on the original fixtures.
The same tests still passed after the following deliberate changes, each
in isolation. The first three remove coverage without changing a single
byte of the guest's output.

| Probe | Original assertions | With [human.patch.txt](human.patch.txt) |
| --- | --- | --- |
| Prepare board 1 CPU in place of the human in both automatic halves at 18 MiB | Pass | Board mismatch in the plain half |
| Omit the direct human selector callback at both loads | Pass | First human fails `selections == 1` |
| Supply the entire board 1 CPU row to the automatic comparison instead of the human row at 18 MiB | Pass | `human_pairs == 1` fails at that load |
| Set unrelated player flag 0x02 on the human in both automatic halves at 18 MiB | Pass | Pass |

The first change keeps the original arguments. The third also changes
the expected input. Both rows require silence, so checking the prepared
bytes against the received arguments alone misses the third change.
The original direct `calls` counts reads of the selector result. The human
callback should run but make zero reads.

The proposal reads back the board, tag, seat and CPU bit before direct
entry and each automatic execution. It checks the human row describes a
supported two-arrow choice, counts direct selector callbacks separately,
and requires one human per path per load when the trial functions return.
The fixture table and the immediate recovery turns after both overlaps
stay in place. This is a narrow check. It assumes the existing pair loop,
does not verify every field or every other row, and establishes no defect
in the observer. No game ran. Desktop loading and observation remain #6.

## Reproduction

Use trusted private disposable copies of the head above with no archived
supplements. On x86-64 Linux use CPython 3.13.5, GCC 14.2.0 and Debian
Clang and LLD 19.1.7. Verify all 12 files in `build/cache` against the
lengths and SHA-256 values in that head's `tools/setup.py` and
`tools/live.py`. Run unprivileged with a clean environment, no credentials,
private HOME and TMPDIR, umask 077, no core dumps, assertions enabled
in the tests, sockets denied to all children and a 420-second outer timeout.
Stop on any unexpected result. One fresh `make setup` supplied the same
packager to all copies.

Leave the first copy unchanged. In the second, check and apply only
`human.patch.txt` using `patch --batch -F0 -p1` on standard input, first
with `--dry-run`. Reject offsets. Copy the inspected [probe.py.txt](probe.py.txt)
into each as `build/probe.py`. Run from each root, selecting `before` for
the first and `after` for the second.

```sh
make test
LLVM=19 python3 -B -m tools.live > build/results
LLVM=19 python3 -B build/probe.py before > /dev/null
```

Both passed 388 C and 10 Python checks. Both clean driver runs matched
byte for byte, including the 3,676-byte package's SHA-256 receipt
`cb0bece29ade9fc3a0c86fe1fc38569736c80eff95b4e3e26a40f01c9ff0eade`.
The probe uses the same driver to compile temporary test copies. Each
clean guest run matched all 2,830 bytes from hook resolution onward,
including 32 CPU records, SHA-256
`f703ba1445c90a44b8e3ca23dcf1535125f4c1c1b417ed7db30d35d697be5f92`.
Each change ran in a fresh process with a 60-second timeout. A pass
required exit zero, the intended change count and identical stdout.
Each rejection required SIGABRT at the indicated assertion.

As a separate control, in a third copy replace the single human literal
`{0, 0, 2, 0, 0, 128, 0}` in `tests/live.cpp` with its neighbor
`{0, 0, 2, 1, 1, 128, 0}`. This removes the human from both paths and
loads at the source. The original driver still returned zero with the
same output. Applying just the proposal to this changed table and
rerunning the driver gave exit 1 with child SIGABRT at `humans == 1`
after the first direct load.
