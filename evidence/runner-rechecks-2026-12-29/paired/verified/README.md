# Revised child status · independent verification · 29 December 2026

The revision addressed the three demonstrated failure cases in these local Linux checks. No hosted result or approval is implied.

Verified revision inventory SHA-256 a957261a868b1178827019073c1012fb3d2be514dfb7d860b89b9805758a5058 and all five entries. On #16 b4e52f65143d5ae920364cff91db03074d42e219, rechecked the four paired typed v9 source pins, 12 copied inputs and rebuilt packaging tool. Applied only the revised patch to a fresh typed copy at strip level one with zero fuzz.

## Command status

On CPython 3.12.14 and 3.13.5 a temporary C fixture printed the original pass counts and exited 23. Each row sets SIGCHLD before exec. The Make command uses GNU Make 4.4.1. Counts are separate from exit codes.

| Entry | Inherited disposition | Typed v9 exit | Revision exit | Revision observation |
| --- | --- | ---: | ---: | --- |
| python3 -BS -m tools.results | Ignored | 0 | 1 | Guard diagnostic before compilation, totals unavailable |
| python3 -BS -m tools.results | Default | 1 | 1 | Fixture ran, Error 23, 415 passes |
| make -s test | Ignored | 2 | 2 | Fixture ran, Error 23, 415 passes |
| make -s test | Default | 2 | 2 | Fixture ran, Error 23, 415 passes |

Make did not trigger the guard here. To reproduce under the revision recipe's private offline controls, run the accompanying make-probe.py.txt through /usr/bin/python3 -IBS with either disposable tree as its sole argument. Put each tested Python first on PATH in turn. Bound each probe externally to 60 seconds. The script prints observations.

On 3.13.5 the revised status probe also refused ignored SIGCHLD for both live CLI modes before compilation, exit 1 with 72 unrun. Default disposition and a freshly compiled C++ child exiting 23 after all markers gave 487 passes, status 23 visible, command exit 1 and no records forwarded.

Both interpreters rejected a custom handler at native entry and again when installed between the native and packaged stages. The handler remained installed. Packaged trials stayed unrun, with unknown native totals at the first gate and 415 known passes at the second. An initial wrapper interfered with four nested tests. Restoring the original native function before discovery isolated the second gate.

## Interrupts, counts and types

- On both interpreters the precise post-wait SIGINT retained status 23. One and two interrupts during the ignored-child probe both gave child −9 and driver −2. On 3.13.5 all nine prior group cases passed, including unavailable progress and partial 18/1/53 totals.
- Clean combined command exit 0 with 388 C, 27 Python, 36 direct and 36 automatic passes, 32 records and the expected LLVM 18 package digest 0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10. Both versions forwarded three binary payloads, withheld two and handled one simulated launch failure.
- The core type runner's Node spawn failed with EPERM. Direct installed Pyright 1.1.414 under Node v24.22.3 with core/scripts/types-hidden.mjs, the exported PYRIGHT settings and the disposable revision as execution root analyzed all nine Python files under tests and tools with zero diagnostics. This leaves wrapper and architecture checks unverified.

These bounded cases do not establish arbitrary timing, launch interruption, a third signal, competing child reapers, integration or actual play.
