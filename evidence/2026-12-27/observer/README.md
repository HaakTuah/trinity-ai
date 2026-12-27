# Did the observer report this move?

[Revision and replay precautions](../README.md#which-revision-to-use) · #16

The original paired test reused turn and route values. Replacing a line
with the last one for the same seat and arrow could leave every byte
unchanged. The [test proposal](current-move.patch.txt) adds three pairs
for each P1 arrow, without reloading the observer. Each pair runs the same
guest with hooks off and on.

| Actor | Turn | From | Expected report |
| --- | ---: | --- | --- |
| CPU | 3 | 010/007 | Arrow 1 to 015/002 or arrow 2 to 014/003 |
| Human | 8 | 073/001 | None |
| CPU | 12 | 067/023 | Arrow 1 to 110/009 or arrow 2 to 032/101 |

The last two guests index a table with the selector result and return 45
for either exit. The final byte is written in the return delay slot. The
plain guest’s final destination supplies the expected link. A scheduled
link alone cannot prove movement or a write if the old bytes already match.

## Results on the proposed tests

For **each** LLVM 18 and 19 package, at **each** of `0x81000000` and
`0x81200000`, there were 18 direct cases (8 reports) and 24 automatic
pairs (12 reports). The [guide proposal](live-docs.patch.txt) reflects
that split. All 96 automatic pairs across both packages and loads agreed
on call order, registers and 8 MiB of guest memory. Only the 48 supported
hooked turns emitted a report. A separate rebuild reproduced the clean
results. Dropping the selector hook failed the dispatch assertion.

The #16 harness runs native code and can fetch missing inputs. Block
network access externally for setup and testing, including child processes.
In each disposable checkout, put all 12 verified local inputs from the
[build inventory](../version-review-20261227.md#recovering-a-build-comparison)
in `build/cache/`. The six setup files alone are insufficient. Complete
`make setup` before following `docs/live.md` for the two packaged runs,
`LLVM=18 python3 -B -m tools.live` and `LLVM=19 python3 -B -m tools.live`.

For fault injection only, place the [substitute writer](sink.hpp.txt)
at `tests/sink.hpp`. In `tests/automatic.hpp`, insert `#include "sink.hpp"`
immediately before `static void run`. Replace only the automatic debug
target `__osRdbSend_recomp` with `misreport`. Set both `FAULT` and `PICK`
(1 or 2) for each fresh process. Disable core dumps and keep output
seekable.

The original accepted all 24 stale substitutions across both
packages for `turn`, `from-chain`, `from-space`, `next-chain`, `next-space`
and `whole`. Each proposed run failed at `actual == want` on the first
affected load. Both versions rejected `seat` and `arrow` controls. These
faults were injected after observation. No defect in the mod was shown.

## Independent controls on the original head

Separate probes found silence on 24 temporary actor changes at callbacks
and four human entries, followed by 28 correct CPU reports. Changes entirely
between callbacks remain invisible. A separate 144-pair stack check matched
46,080 live caller bytes across 808 dispatches. Starting with different
destination bytes exposed all 12 deliberate omissions in the plain guest.

The two probes below need no cache or packaged setup. Copy
[replay.c](replay.c.txt), [check.cpp](check.cpp.txt) and the test proposal
into `build/` as described above. From the #16 checkout root, run each
command in order and stop on failure.

```sh
cc -std=c11 -Wall -Wextra -Werror -pedantic -O2 build/replay.c -o build/replay
build/replay
sed -n '/^enum Overlap /,/^static std::string record(Trial t) {/ { /^static std::string record/!p; }' tests/live.cpp > build/trials.inc
sed -n '/^+struct Fork {/,/^+};/s/^+//p' build/current-move.patch > build/fork.inc
sed -n '/^+        const Fork human{/,/^+        }$/s/^+//p' build/current-move.patch > build/extra.inc
g++ -std=c++20 -Wall -Wextra -Werror -pedantic -fsyntax-only build/check.cpp
```

The [restore probe](../version-review-20261227.md#repeated-records)
passes 77 assertions. The C++ check compiles only. It rejects all 146
same-outcome row substitutions and checks immediate recovery after an
overlap. Check the original 18 rows separately. The six new pairs can
mask missing controls in a combined presence check.

## SHA-256 of restored files

```text
1f8eb9237dffb35f035be43807d15060655b88e5b0c5bd9e573beefb57585760  current-move.patch
feb59f0b8cd04d7ab7a788242805acd6c1b768ff4829a408b6e0c65736eb459f  live-docs.patch
aa512f71cc3af13f58c0ea704647a0882caec7f3eb543213d27ac7edbe4ae406  sink.hpp
cda5ee35e68bd4a32b50f32f0dbd40bb4c1e0384705a4528959795e551afa5ab  replay.c
63c94125a69e226f8d757f7f78a7e9d114b1bf5aa282bf748c3dcbeca765c314  check.cpp
```
