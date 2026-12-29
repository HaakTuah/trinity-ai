# Independent follow-up on the slot correction

29 December 2026 UTC. Local evidence for #18 and #26 only. The two slot findings are resolved. A standard-library coroutine fixture can still pass without running on CPython 3.12.14.

I used `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`, standalone v9 and its type supplement at `19cf1662a2dddee432d50a5951613917991729ab`, then the fixture patch followed by the slot correction. Git apply and GNU patch with zero fuzz gave identical files. SHA-256 values follow.

| Input or recovered file | SHA-256 |
| --- | --- |
| fixtures.patch.txt | 27229f7b733f93fb6244d06d9a1efa0402f423baf0983785a90ed1b883eab37d |
| slots.patch.txt | 82b64c25e0099f21b853ce8352aa77cb3fc8e1bdc6a3eda5cf7a7d6bccbb20f3 |
| tools/results.py | e631e5a32ca04a68f927f19d35d7b103641d654e709175b09764f24fa3f89d51 |
| tests/test_results.py | bc03a66fa80debb80116bc4e4e582ff325dbbb66032278588ff01883dbaea30a |
| partial.py | ac73f7c18ab43bed27b7039f7f3cb920a9ee25a40b146c42b913e556542817bb |

## Blocking regression in tools/results.py lines 90–94

A class can declare setUp or tearDown with functools.partialmethod bound to an async method. Python 3.12 recognizes the bound hook as a coroutine function but misses the descriptor read by getattr_static. Python 3.13 recognizes both. The revised check resolves staticmethod and classmethod but leaves partialmethod unresolved.

Use the archive's offline precautions with assertions enabled. Run `python3 -IBS build/review/partial.py build/candidate build/revised` with each interpreter. The first tree has the fixture patch alone over typed v9, the second also has the slot correction. Read each child's status and totals, the warning and the entry markers. Neither hook body ran in any row.

| Either hook | Passed/failed/unrun | Command exit | Warning | Body |
| --- | --- | --- | --- | --- |
| First proposal, both versions | 388/1/0 | 1 | no | teardown case only |
| Revised, 3.12.14 | 389/0/0 | 0 | yes | both cases |
| Revised, 3.13.5 | 388/1/0 | 1 | no | teardown case only |

Rule: core/tasks/test-writing.md, A test that did not run is counted as not run
Job: asked

## Verified controls

- The two additional tests failed on the first proposal with 416/2/0, make exit 2. Corrected execution passed 388 C assertions and 30 Python methods. Unprepared execution failed with 418/0/36, exit 1.
- On both interpreters the original slot reproducer entered the original method twice, reported the second assertion and exited 1 with 389/1/0. The existing dictionary entry and slot identity survived. Setup-initialized teardown slots and properties ran both cleanups.
- Direct, static, class, instance and slotted coroutine hooks were rejected on both versions. Correct async hooks kept their effects. Skips and expected failures failed the command. The earlier limits on hooks replaced after test start and FunctionTestCase callbacks remain.
- Both interpreters passed the archived return, adapter, binding, command, guard and interruption comparisons. No prepared build or hosted run. The verified Node v24.22.3 and three local locked dependency sets read the corrected tree against `7709cab3d9f9e52b69f04e328057a76b4b17efde` under an external network guard. Shape read 39 functions and 70 imports. Pyright 1.1.414 read nine files with zero errors. The copies wrapper passed 11 checks. Lychee, zizmor and actionlint were unavailable.
