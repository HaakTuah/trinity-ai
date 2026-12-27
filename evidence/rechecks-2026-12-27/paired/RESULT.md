# Paired runner interruption evidence, 2026-12-27 UTC

Prepared by Codex for #16 and #18. Local synthetic checks only. The test
tree is #16 at b4e52f65143d5ae920364cff91db03074d42e219 with the archived
overlay and its invalid-progress supplement, applied in that order. No
optional moves or standalone #26 patch. The original #16 baseline passed
388 C and 10 Python checks. The unmodified combined tree passed 388 C
and 22 Python checks, then 72 packaged checks, 482 overall. Its two loads
each exercised 18 direct trials and 18 automatic pairs. The driver rebuilt
and verified the package. The child emitted 32 synthetic records.

## Observations

Triples are passed/failed/unrun. The table reports packaged checks and
the status of the combined CLI. Native counts stayed at 410/0/0 throughout.
Unknown packaged counts produced a known overall total of 410/0/0 only.
All negative cases failed the command.

| Condition | Child | CLI | Packaged |
| --- | ---: | ---: | --- |
| Clean, also instrumented control | 0 | 0 | 72/0/0 |
| Explicitly unprepared | No launch | 1 | 0/0/72 |
| Compiled executable moved before launch | No launch | 1 | 0/0/72 |
| Progress deleted after completion | 0 | 1 | 0/0/72 |
| Progress emptied after completion | 0 | 1 | 0/0/72 |
| Before first automatic trial on second load | 0 | 1 | 54/0/18 |
| After its opening marker | 0 | 1 | 54/1/17 |
| Complete markers then nonzero exit | 37 | 1 | 72/0/0 |
| Complete markers plus invalid byte then nonzero exit | 37 | 1 | Unknown |
| Invalid byte or extra opening marker after completion | 0 | 1 | Unknown |

The child checked all prior marker bytes before each injected change.
Both missing and empty streams yielded 32 records despite 72 reported
unrun. The partial cases yielded 24 records. Complete progress with exit
37 showed 482 passes and the child error. Adding the invalid byte hid
both the child exit status and CalledProcessError. Neither failed child
forwarded its captured output. Do not infer success from totals alone.

Separate prepared Python cases all exited 1 with 72 packaged passes.
An assertion and skip followed by class cleanup exiting zero prevented
the last method and gave 482/1/2 overall. Import exit zero and an ordinary
generator each gave 482/1/0. Exit zero in load_tests left Python unknown
and 460/0/0 known. This does not rule out warning-filter overrides.

In a separate disposable copy a diagnostic on stderr confirmed C finished
388/0. An added Python test raised SIGINT in its own process. Neither
make test (exit 2) nor the combined CLI (terminated by SIGINT, subprocess
return -2) reported any suite or overall totals. No packaged child ran.
The signal targeted one process. Group interruption remains untested.

## Reproduction and scope

Use a fresh trusted private checkout on x86-64 Linux with 4 KiB pages,
JIT support, Python 3.13.5, GNU Make 4.4.1, GCC/G++ 14.2, GNU patch 2.8
and verified local LLVM 18. Keep credentials and game files out. Use
private build/home and build/tmp for HOME and TMPDIR, restrictive umask
077, core dumps off and external network denial for every step, including
setup. The inspected guard denied socket and connect. It does not isolate
files. Do not run with assertions disabled.

Run the five scripts in build/ from the checkout root through that guard
with Python -IBS. Pass prepare.py three directories in order. The first
holds the two verified patches. The second holds inputs.sha256 and cache/
under a build/ directory. The third holds the previously verified LLVM 18
tools.json, four matching local Debian packages and their llvm/ tree.
Use an absent build/trial. The script archives just the project sources,
tests, tools, checks and build files. It verifies the cache and LLVM bytes,
then runs make test, make setup and python3 -B -m tools.live --prepare.
No installation or download is needed.

Pass the LLVM directory alone to each remaining script. clean.py runs
python3 -B -m tools.live --with-native under LLVM 18 without substitutions.
edges.py recompiles each child. Only the failed launch wraps compilation
to rename its output. All post-launch faults are extra C++ statements in
a scratch copy. python_cases.py adds individual discovery fixtures and
reuses one fresh unmodified child at the compile step. interrupt.py adds
the stderr counter and signal test. No emitted record, progress stream,
game input or captured process output is included here.

The archive and prior probes were consulted read-only. Read the project
startup, other-builder, security, test and live guidance. No helpers,
hosted checks, implementation changes, gameplay or #6 evidence.

## SHA-256

```
148c20c8deab0ccd23c7b2894a38aa543113ecaf7eb63652a8b4edfcbd360c71  overlay-b4e52f65.patch
25e2eb96e95888786ab2ad0bedeebf5599a6dd1dc64f578ab7962d8ccadbb9fa  invalid-progress.patch
b8b1d84cec21127370f8dcb58bfce58101e55f73091387d343d775785d089121  offline.py
f89a0e6e3f217bf12d6ca3f3b86bba2bc851674d258b6af01ccadf10094f9911  inputs.sha256
6e0dfc22e9ceeb5c098c17a20675a5f768a91a3d1b8461626fc1c46031f788c3  tools.json
0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10  trinity_ai.nrm
a80cf08b76ed6d4c5e86ffcc9eb2575176826ba59d99f4b4d6734afca10f1a19  tools/live.py
126424d405b0c0d4e5a48ec5c89d4856c6bd8621fd647fda5a6bbbf53ec95ee7  tools/results.py
1111ce1055eac810a82cffc5c0cd0c7c6410cb6e3b0e5e37cda830a3cf45bafb  clean.py
aa1a85bc7a05edc08925a079ac28a6282ed55324184362f1f3c57abec43901f8  edges.py
96c312e4035266a58ed3b90a7b3da3185723cd893332141bed059c92a67f4b1a  interrupt.py
d01f40424bfc41bb3beef741da7d5b6279a671e33e817b43a02a172dc2a29cb3  prepare.py
f87526bd1301ce674dbc90c6f76e78f691e2001556743d76809c764671582366  python_cases.py
```
