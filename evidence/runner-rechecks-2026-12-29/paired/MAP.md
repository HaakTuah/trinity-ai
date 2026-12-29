# Independent local check of the paired child-status proposal

29 December 2026 UTC. **The revised paired tree passed the preferred header map, Python types and all 11 local wrapper checks.** The actual selector kept all six proof paths for the three Python changes together. This checks source analysis and path conditions only.

## Inputs and reconstruction

- #16 `b4e52f65143d5ae920364cff91db03074d42e219`, comparison base `7709cab3d9f9e52b69f04e328057a76b4b17efde`.
- [Archive](https://github.com/HaakTuah/trinity-ai/tree/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/shape) verified against the digest in #1 and all 77 listed files. The nine paired v9 files with the type supplement matched PAIRED.md. The initial 14-file test and tool inventory matched SELECTION.md's probe.
- Use the exact #27 map at `a59daee8e89da5f19fd2a677d9c547ec15c02a99` with only the archived header variant. Apply only `paired-revised.patch.txt` over the paired sources. Both patches applied with zero fuzz. No standalone runner patch, baseline change or workflow edit.

| SHA-256 | Item |
| --- | --- |
| a957261a868b1178827019073c1012fb3d2be514dfb7d860b89b9805758a5058 | Proposal SHA256SUMS, five files verified |
| 1cdf7d36fed3bedf74a135cc40c6f322928eccdb47910b9407653d6df6085f1c | paired-revised.patch.txt |
| eea4db11d02b09172ccd26db01d475de3360f857831c13b8dc6fcdcb3fd66cd0 | checks/shape.json |
| 53520fea0f724018213c443c507dcbb03d298187bb20b76e36d4b6b9bfe40aa4 | tools/live.py |
| 88e4eea87f5db0aa0ff2d4d89882345793b2540c7d4341aa14c0f055c60efd75 | tools/results.py |
| a77dec1d3511e9329634b8cb72c52d6326dd1904ae108c9bfe49249742202d52 | tests/test_results.py |
| 8457dc9968925c394a503d2b7b4ec0bb9835cac94e09962d2935b8860f1785c0 | Revised inventory, SHA-256 lines sorted by path |

## Results

The direct shape command read 41 functions and 72 imports. The Python reader identified `signal` and `require_child_status` at tools/results.py lines 7 and 160, and `run_child` at tools/live.py line 135. The reporter remains in the tools domain and the driver in platform. The header maps to live. Native code has no language reader. The platform list names fcntl. A pass cannot establish portability or signal behavior.

Pyright 1.1.414 read nine files with zero errors. The general type config is absent. The printer and copies wrapper passed 11 checks. All three commands exited 0. Used the archive's RUNNER.md settings, Node v24.22.3, verified installed versions, addresses and integrity records for 8 core, 9 parser and 4 types packages, a clean unprivileged environment and a separately verified external network guard. Lychee, zizmor and actionlint were unavailable.

## Selection and literal path check

Used the archived header probe with only the three changed file digests and their inventory digest updated, then added joint and literal cases. The selector source, map and workflow pins and all original assertions stayed in force. The survey used the header map alone. The parsed workflow was #26 at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`.

| Synthetic change passed to select-reach.mjs | Selected | Native path match | Prepare and live path match |
| --- | --- | --- | --- |
| guest.hpp, automatic.hpp or turns.inc separately | All nine paths | all | all |
| Each revised Python file separately and all three together | Six proof paths | Five native terms | tests/live.cpp |

The six paths are tests/live.cpp, tests/observer.c, tests/test_party_trial.py, tests/test_results.py, tests/test_setup.py and tests/test_verify.py. No actual selection above yielded a named turn list. Separately feeding the literal value `" tests/turns.inc "` to the parsed path terms matched prepare and live alone. Neither near miss (turns.inc.old and notturns.inc), either header alone, nor none matched any of those terms. These checks do not execute workflow steps or establish hosted status, package behavior or trial outcomes.
