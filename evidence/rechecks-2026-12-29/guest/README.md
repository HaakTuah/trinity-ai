# What reached the synthetic guest?

29 December 2026 · Independent local check for #10 and #16

The [completion check](https://github.com/HaakTuah/trinity-ai/tree/7ad83625b08676167e27846081f7ebee3f1fd6f5/evidence/observer-2026-12-29/completion)
credits the arguments of finished trials. Changing an argument in the original
schedule was caught. Changing the memory prepared for that argument could
still pass. The clean fixture supplied the intended inputs in the checks below.

## Reproduction

Use the [completion replay instructions](https://github.com/HaakTuah/trinity-ai/blob/7ad83625b08676167e27846081f7ebee3f1fd6f5/evidence/observer-2026-12-29/completion/README.md#repeat)
with LLVM 19. Base `835485491f45bdd813a9d2cc4f619340061398f8`, head
`b4e52f65143d5ae920364cff91db03074d42e219`. Restore the
[move proposal](https://github.com/HaakTuah/trinity-ai/tree/b4ee4c9578363bfe2f428dae4a3afb6ca734a82e/evidence/2026-12-27/observer)
first. Both patches applied without offsets. Verified both manifests, their
15 and 5 listed files, all six new blobs against the saved commit, and all
12 cache entries. A fresh setup supplied the packager for all three copies.

On x86-64 Linux with CPython 3.13.5, GCC 14.2.0 and Debian Clang and LLD
19.1.7, all three passed 388 C and ten Python checks. Each ran 36 direct
trials. The original ran 36 automatic pairs and both proposals ran 48.
Each produced the same 3,676-byte package with SHA-256
`cb0bece29ade9fc3a0c86fe1fc38569736c80eff95b4e3e26a40f01c9ff0eade`.
The archived probe reproduced all eleven outcomes on both proposals.
Eight accepted faults with identical stdout now aborted. Omitting a store
with a distinct starting value already failed. Both valid changes passed.

For the additional checks use the supplemented copy. Keep a private
checkout, empty private home and temporary directory, all children offline,
no credentials, no core dumps and a 420-second outer timeout per command.
Inspect [guest-inputs.py.txt](guest-inputs.py.txt) and copy it to
`build/guest-inputs.py`. Run from the checkout root and stop on any failure.

```sh
LLVM=19 python3 -B -m tools.live > build/results
LLVM=19 python3 -B build/guest-inputs.py completion
LLVM=19 python3 -B build/guest-inputs.py readback
```

Both modes compile temporary tests against a fresh package. The clean
executable must reproduce the 40-record guest transcript exactly. Each
change runs in a fresh process with a 60-second timeout. Rejections must
be SIGABRT at the intended assertion.

| Deliberate change | Completion | With input checks |
| --- | --- | --- |
| Prepare the original automatic human as a CPU on board 1 in both halves at the second load | Identical stdout, exit 0 | Board mismatch |
| Pass the later CPU's whole fork to both extra human pairs at that load | Identical stdout, exit 0 | Wrong turn |
| Skip the direct human selector callback at both loads | Identical stdout, exit 0 | Missing selector |
| Preload the chosen space byte on the extra human's second arrow | Unchanged space detected | Unchanged space detected |

The extra checks read board, tag, seat and CPU bit before direct entry and
each automatic execution. They check the automatic turn and source and
count direct selector invocations. Passing a different fork changed turn,
source and links together. This experiment does not distinguish identical
tables or verify every table byte, callback, intermediate state or store.
The space test stops at its first failure.

No observer defect follows from changing test fixtures. No party ran.
The [desktop observation](https://github.com/HaakTuah/trinity-ai/issues/6#issuecomment-8085462375)
still needs an unambiguous CPU visit and a silent human control. Keep the
stick centered before the arrows appear. The same seat and turn alone
cannot identify a visit. Keep #6 and #2 open.
