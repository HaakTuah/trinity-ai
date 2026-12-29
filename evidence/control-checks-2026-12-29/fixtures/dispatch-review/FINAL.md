# Independent check of the addCleanup revision

29 December 2026 UTC. **The temporary teardown no longer leaked into the second invocation.** This is a separate local experiment. No hosted run, package, integration or delivery approval.

Starting at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` with standalone typed v9 from `19cf1662a2dddee432d50a5951613917991729ab` and fixture patch `63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb`, apply only the revision `89366bff50cd5fc6e575f4454e798152f6f10ff6fcd9a991ffae870fdcbac4b7`. GNU patch with zero fuzz and Git apply both produced tools/results.py SHA-256 `249beda9dc01be6f1a12edb04d31ed6ee55b548d1e24210f3ad54461b38035d9`. The first experiment was a separate comparison.

CPython 3.12.14 and 3.13.5 agreed. In the repeated-case command both bodies ran. The first override was rejected without executing its coroutine or emitting a warning. The second setup saw the ordinary teardown, which ran once. Overall 389 passed, one failed and zero unrun, exit 1. Separately invoking the same instance twice confirmed that the first invocation alone failed and named the remedy. The earlier experiment failed twice and never ran ordinary teardown.

At tools/results.py lines 82–86, addCleanup registers the inner stack after setup's own cleanup. Standard unittest unwinds last-in first-out, so the temporary guard is removed first. Closing the drained stack again at stopTest had no observed effect. This conclusion relies on normal cleanup order and the tested FunctionTestCase callback fields. It does not cover arbitrary wrappers, cleanup callbacks returning awaitables or replacements during asyncTearDown.

Both versions passed 419 native checks and all seven dispatch comparisons. The repeated slot, partialmethod, expected failure, skip, isolated async controls and 23 archived method checks kept their expected outcomes. Both misplaced callbacks failed separately with 388 passes and one failure each.

With the prior external network guard, three locked package sets and Node v24.22.3, direct shape read 40 functions and 71 imports. Pyright 1.1.414 read nine files with zero errors. The copies wrapper passed 11 checks against `7709cab3d9f9e52b69f04e328057a76b4b17efde`. Lychee, zizmor and actionlint were absent.
