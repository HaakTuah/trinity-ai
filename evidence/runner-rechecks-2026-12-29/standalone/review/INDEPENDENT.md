# Independent local assessment of the #18 and #26 fixture proposal

29 December 2026 UTC. Stance adversarial. Score 7 of 10. Keep the proposal as recovery evidence. No delivery approval.

Tested `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` against `7709cab3d9f9e52b69f04e328057a76b4b17efde`. Recovered standalone v9 and its type supplement from `19cf1662a2dddee432d50a5951613917991729ab`. Verified the archive list digest in #1, all 77 files and 22 standalone inputs. Verified the two patch digests from the runner guide. GNU patch with zero fuzz and Git apply gave identical runner, test and driver files after all three patches. Git diff whitespace check passed.

| SHA-256 | File |
| --- | --- |
| 27229f7b733f93fb6244d06d9a1efa0402f423baf0983785a90ed1b883eab37d | fixtures.patch.txt |
| ea68af9cef374472749a02c4eda3b37585b312cf51997ded37f6cc883f0c113a | fixture.py.txt |
| cc44721a20ce729a71fd852fce0863bf979469b60c33d7e4e514fb6f17a74622 | RESULT.md |
| 1960df63d68bc41ccae4f3c32774c5fc080023a8a90256c4296e69c515c35c24 | tools/results.py |
| caa521f4ae442b2a3c796e7cd296f8a0f0bdc438c64882651bd41aaaf567d144 | tests/test_results.py |
| 4aa3ec9f96cc54c6d07b7dab2c5b3e13a9517824ba98d752c1253693d3f00812 | tools/live.py |
| bcf44b5bac514d8970cbfae327f9b044164e7d4134b181d2085e2e1c6f049c13 | cli.py |

## Findings on CPython 3.12.14 and 3.13.5

1. **Blocking.** At `tools/results.py` lines 55–61, a slotted method can be replaced between invocations. A same-named entry in the instance dictionary is normally hidden by the slot. The standard library's patch.object saves the dictionary value first, then restores it by assigning to the slot. Running the same case twice can silently substitute another function and lose an assertion. Explicitly check both the original slot identity and repeated assertion behaviour. Decline unverified substitutions.

Run `python3 -IBS build/review/cli.py build/typed` and `python3 -IBS build/review/cli.py build/candidate` from the checkout under the offline precautions in the archive. The probe prints observations. Check both markers, the assertion, child status and totals. A successful probe alone proves no runner pass.

| Command | Entries | Second assertion visible | Overall passed/failed/unrun | Exit |
| --- | --- | --- | --- | --- |
| Standard unittest discovery | original twice | yes | 1/1/0 Python | 1 |
| Typed v9 driver | original twice | yes | 388/2/0 | 1 |
| Proposal driver | original then fallback | no | 390/0/0 | 0 |

Rule: core/tasks/test-writing.md, A test that did not run is counted as not run
Job: asked

2. **Regression.** At `tools/results.py` lines 84–86, looking up tearDown at test start can abort a valid suite. Two methods on a TestCase with an ordinary tearDown slot populated in setUp both ran with their cleanups on typed v9. The proposal raised AttributeError before setup and counted both unrun. A property returning a cleanup initialized in setUp reproduced the same problem. The proposal limits its descriptor claims. This also affects ordinary slots.
Job: unforeseen

3. **Limits.** Both trees passed 389/0/0 with only a warning when setUp assigned a coroutine to tearDown or FunctionTestCase received an async teardown callback. Neither executed the hook assertion. These examples fall outside the documented check of hook declarations visible at test start. Treat the focused comparisons as specific evidence only.
Job: unforeseen

## Replays

- Both interpreters agreed. Original 401, v9 414 and typed v9 414 passed. The two added tests alone failed against typed v9 for the expected reasons with 414/2/0 and make exit 2. The proposal passed 416 including 28 Python methods. Explicitly unprepared execution returned 1 with 416/0/36.
- All six focused observations matched on each tree including actual hook and method entry. Correct async setup and teardown ran their success and failure assertions. Misplaced declarations failed in the proposal without a coroutine warning. The ordinary slot ran and passed. The generator slot failed without entering. Repeated ordinary slotted hooks restored correctly. An expected failure, alone or with a misplaced teardown, failed the command once. A skipped case stayed unrun and failed the command.
- The candidate passed the five return cases, ten adapter cases, 20 synthetic command and interrupt cases, nine method commands and 23 guard cases. Groups overlap. No prepared package, game data, hosted run or integration covered.
- Node v24.22.3 matched the archived binary digest. Three lock and manifest pairs matched the checkout. Installed metadata for 8 core, 9 parser and 4 types packages matched versions, addresses and integrity records. Eight development-only packages and optional Darwin fsevents were absent. No install. Shape read 39 functions and 70 imports. Pyright 1.1.414 read nine Python files with zero errors. The general types config is absent. The printer and copies wrapper passed 11 checks and exited zero on two direct runs. Lychee, zizmor and actionlint unavailable.
- Credential-free, unprivileged Linux execution with private HOME and TMPDIR, bounded commands, core dumps off and a separate seccomp guard denying socket, connect and io_uring_setup, tested for socket and connect denial before execution. Guard digest af72a4be34e07b12bb703339b52b84a2da0848e6fef0a0007e749655520f132c differs from the unavailable historical guard. Node needed an approved environment outside the ordinary sandbox for local Git. The GitHub branch search found no stop branch. Direct ls-remote was unavailable.
- Excluded harness observations. A concurrent baseline build collided on its executable and was repeated alone. One extra digest pipeline returned shell status 1 despite printing eleven passes. The direct runs provide the wrapper evidence. An initial CLI fixture constructor did not accept discovery's method name and was corrected before measurement.
