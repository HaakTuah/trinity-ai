# Paired #18 child status · 29 December 2026

This is a separate local candidate on #16 b4e52f65 with paired v9 + types. Apply only this patch to that base. It includes the earlier interrupt work. Keep the first proposal separate and held. No hosted check, integration, game material or actual play.

## Why the command could pass

With SIGCHLD inherited as ignored, Linux can discard a child's exit status. CPython's subprocess wait can then substitute zero. The independent review reproduced this with a compiled packaged child exiting 23 after 487 passes. Here the same condition affected native checks on typed v9. A C fixture printed its success totals and then exited 23. Make reported Error 23 but tools.results exited 0.

The candidate checks the signal disposition before native checks and again before the packaged build. Where SIGCHLD exists, it refuses a nondefault disposition, including a custom handler, without changing it. The interrupted child wait runs on one worker so a Python SIGINT in the main thread cannot interrupt that worker's waitpid. The nonzero status check is inside the interrupt handler's scope. A second interrupt during the 0.25 second grace wait triggers the same kill and reap as a timeout. The driver re-raises the interrupt with the child's signed status. The archived draft fixture now mocks Popen and verifies the command and wait in addition to the six original outcomes.

## Observed offline

- CPython 3.13.5, ignored SIGCHLD across exec. Each of tools.results, tools.live and tools.live --with-native exited 1 with the diagnostic before compilation. No fixture ran. Both live commands reported 72 unrun. Unknown native totals remain unavailable.
- With default SIGCHLD, an injected final exit 23 in the C fixture failed tools.results with 415 passes and exit 1. A separate final exit 23 in the real compiled C++ fixture failed the combined command with 487 passes, status 23 visible, exit 1 and no records forwarded.
- CPython 3.12.14 and 3.13.5. The trace probe sent SIGINT just after the waiter returned 23. The revised driver terminated by SIGINT (−2) with 23 visible. A child ignoring SIGINT sent one or two interrupts. Each time the driver reported child −9 and terminated by SIGINT. The child never reached its voluntary exit. On 3.13.5 both new regression probes had failed against the first proposal.
- On 3.13.5 the prior nine synthetic group cases passed. The patch reapplied with zero fuzz to a fresh typed copy, reproducing the tested source. The archived clean probe returned 0 with 388 C, 27 Python, 36 direct and 36 automatic passes and 32 records. LLVM 18 package SHA-256 was 0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10.

The guard covers CLI suite entry in an otherwise private process. It cannot detect a separate reaper, native signal flags invisible to Python, subsequent disposition changes during a suite or arbitrary signal timing. The tests do not establish behavior during launch or further interruptions of cleanup. Valid shortened progress remains ambiguous. No static, architecture, or hosted gate is claimed.

## Repeat

Verify SHA256SUMS here. The three probes adapt the independent review with inventory digest a70bb4a0eb5b7f44ce9433092cb0e993ac8751d556e32d3ff25674d05dbdc625. Read all files before use. Follow the [paired guide](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/README.md) in a private disposable checkout. On #16 apply the overlay and invalid-progress from a38eea97, paired-v7 then paired-v7-v9 and the standalone v9 type supplement from 19cf1662. Leave optional moves and full standalone patches out. Keep any historical backup confined to this experiment. Prepare a disposable copy at build/paired with the verified 12 inputs and local packaging tool.

Use unprivileged x86-64 Linux, private HOME and TMPDIR, umask 077, core dumps disabled, no credentials or game files, assertions on and external socket denial throughout. Use the verified LLVM 18 environment and bounded supervision. Put these five files under build/revised-evidence in the outer checkout. The probes launch private sessions. The boundary and repeated-signal probes target only their own driver.

    patch -d build/paired --batch -F0 -p1 -i "$PWD/build/revised-evidence/paired-revised.patch.txt"
    make -s -C build/paired test
    /usr/bin/python3 -IBS build/revised-evidence/status.py.txt build/paired
    for py in python3 /usr/bin/python3
    do
        "$py" -IBS build/revised-evidence/boundary.py.txt build/paired
        "$py" -IBS build/revised-evidence/twice.py.txt build/paired
    done

For the normal build use paired/v9-clean.py.txt from the guide, following its LLVM directory layout. The prior group.py.txt is an additional probe only. No earlier interrupt patch is needed.
