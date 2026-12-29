# Independent check of the standalone teardown experiment

29 December 2026 UTC. **The two demonstrated false passes were rejected. A temporary teardown can leak into the next invocation.** This finding concerns the experiment alone. No integration, hosted execution or packaged trial.

The reference was `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` with standalone typed v9 from `19cf1662a2dddee432d50a5951613917991729ab` and the single fixture patch `63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb`. Applying `experiment.patch.txt` (`367f6b975dafb775e832b906ba1efdf7d9477a5155152a29fcfbb4857a7b73cb`) with zero fuzz changed only tools/results.py, to `721783b44c0459f35ec8148f3c18aef4e182fb2da38ea00d98bb324b61f20401`.

## Reproduction

CPython 3.12.14 and 3.13.5 agreed under the reference review's offline guard. Both trees passed 419 native checks. The seven supplied dispatch cases matched. Both late assignment in setUp and the FunctionTestCase teardown callback changed from 389/0/0 and exit 0 with a warning to 388/1/0 and exit 1 with a remedy. Neither async callback ran. A deliberately failing asyncTearDown reached its assertion. Ordinary, ignored, property, slot, partialmethod, skip, expected failure and 23 archived method checks kept their outcomes.

## Blocking for adoption of this experiment

Run `python3 -IBS build/dispatch-review/repeat.py BEFORE AFTER` from a private checkout with the two tree directories as arguments. Probe SHA-256 `1aee95307fce4d5056e14fac3f1025a06bd1ede1f0d21bd7005ffcfd7b67bce3`. Inspect both commands' output. The probe itself checks that the bodies and C checks ran.

The same ordinary TestCase runs twice. Only its first setUp installs the late coroutine with `self.enterContext(patch.object(self, "tearDown", late))`. Running twice should reject the first hook and let the second ordinary teardown run, for 389 passed and one failed.

- The reference missed the first error but restored the ordinary hook. The second body and cleanup ran. Overall 390/0/0, exit 0.
- The experiment rejected both invocations. The second setUp still saw the first coroutine. Both bodies ran and the ordinary cleanup never ran. Overall 388/2/0, exit 1.

At tools/results.py lines 64, 80, 95 and 128 the runner creates its inner patch after setup but closes it after unittest's cleanup. That reinstates the temporary value unittest just removed. The documented limits cover callback detection. They should separately flag this restoration failure and its effect on repeated cases.
Job: unforeseen
