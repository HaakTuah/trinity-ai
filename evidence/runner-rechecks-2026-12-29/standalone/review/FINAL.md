# Independent local replay of the final #18 and #26 fixture proposal

29 December 2026 UTC. **Both earlier findings are resolved in the tested cases.** This receipt covers a disposable standalone copy only. No integration, hosted check, prepared package or game run.

Start at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. Recover standalone v9 and its type supplement from `19cf1662a2dddee432d50a5951613917991729ab` using the archive guide. Apply only `typed-v9.patch.txt` to that typed copy. Omit both intermediate fixture proposals. GNU patch with `--batch -F0 -p1` and Git apply reproduced identical files. Git diff whitespace check passed.

| File | SHA-256 |
| --- | --- |
| typed-v9.patch.txt | 63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb |
| tools/results.py | e7ff68a6a1de8cb87a14150f395aec89bf8ca4656c07e2d574c8dfd3340778ed |
| tests/test_results.py | 5d54e55f3a33b06ae2fb4949085ec627c267b136fbc8794f2671581cac053952 |
| tools/live.py, unchanged from typed v9 | 4aa3ec9f96cc54c6d07b7dab2c5b3e13a9517824ba98d752c1253693d3f00812 |

## Outcomes

Each cell gives passed, failed and unrun counts, then the command exit. The first two rows place only the final test file over the indicated driver.

| Command or comparison | CPython 3.12.14 | CPython 3.13.5 |
| --- | --- | --- |
| Typed v9 with final tests | 415/4/0, 2 | 415/4/0, 2 |
| Intermediate slot correction with final tests | 418/1/0, 2 | 419/0/0, 0 |
| Final make test | 419/0/0, 0 | 419/0/0, 0 |
| Final tools.live --with-native --unprepared | 419/0/36, 1 | 419/0/36, 1 |
| Repeated slot, deliberate second assertion failure | 389/1/0, 1 | 389/1/0, 1 |
| Misplaced partialmethod, each hook separately | 388/1/0, 1 | 388/1/0, 1 |

The final suite ran 388 C assertions and 31 Python methods. The two failing partialmethod subtests on the intermediate 3.12 runner count as one failed method. The final runner inspects the wrapped function. It rejected both misplaced hooks without a coroutine warning, identified the remedy and entered the body only in the teardown case. Ordinary synchronous partialmethod fixtures ran in order. Correct async fixtures ran their passing and failing assertions.

The slot path restores the descriptor's own value. The repeated case entered the original method twice and exposed the second assertion, matching standard unittest. Both the slot and its hidden dictionary entry kept their identities. A teardown slot or property initialized by setup ran both cleanups. Expected failures and skips still failed the command. The archived binding, return, adapter, 20 replay, nine command and 23 guard comparisons passed on both interpreters. These groups overlap.

The guard checks declarations at test start. Both a coroutine assigned to tearDown during setUp and an async teardown callback supplied to FunctionTestCase still produced a warning and a successful command without running the callback on both interpreters. Neither is covered by the declaration check.

## Local checks and offline procedure

Using the archive's shape/RUNNER.md commands and base `7709cab3d9f9e52b69f04e328057a76b4b17efde`, the copies wrapper passed 11 checks. Shape read 39 functions and 71 imports. Pyright 1.1.414 read nine files with zero errors. Installed versions, resolution addresses and integrity records for 8 core, 9 parser and 4 types packages matched the three locks. Node v24.22.3 matched the recorded digest. Lychee, zizmor and actionlint were absent.

For equivalent Linux isolation, use an unprivileged account, empty credential-free environment, trusted PATH, private HOME and TMPDIR, umask 077, no core dumps and no inherited network connections. Use a 45-second supervisor per command. Before launching each command, load a process-local libseccomp filter returning EPERM for socket, connect and io_uring_setup, inherited across exec. Preserve socketpair for local subprocess and asyncio pipes. Require successful filter installation, verify EPERM on socket creation for Unix, IPv4 and IPv6 and on connect with an invalid descriptor, then exec the command with Python assertions enabled. Stop if any check fails. This independently tested filter replaces the unavailable historical guard.
