# Paired package interrupts · 29 December 2026

Local proposal for #18 on the #16 + #26 typed v9 experiment. Synthetic Linux tests only. No proposed workflow, input, compiler or gameplay changes.

## Result

The archived driver surfaced exit 23 without interruption. In the other eight probe rows on CPython 3.13.5, the driver retained the expected counts and terminated by SIGINT while hiding the child's status. A first local attempt to use Popen.wait directly had an inconsistent child observation on 3.12.14. A fast C child then exposed a specific 3.13.5 failure. The child's SIGINT handler called _exit(23), while the interrupted waitpid path reported status 0. The first inconsistency's cause is unproved. Neither intermediate version is included.

The proposal uses one worker of the existing ThreadPoolExecutor to wait for the packaged child, keeping the main thread's KeyboardInterrupt away from the blocking reap. The interrupt handler allows 0.25 seconds for a foreground child to exit, matching CPython's usual grace interval. It kills a still-running child if the wait times out, reaps it, adds the observed signed status to the exception, then re-raises. A negative child status denotes a signal. Ordinary failures still raise CalledProcessError. The archived draft test now substitutes Popen, checks the command, seekability and wait, and still verifies each failure and count. No original PR tests changed.

- On CPython 3.12.14 and 3.13.5, group.py checked nine cases each. With 18 completed markers and a start, ordinary child exit 23 gave driver exit 1. Under SIGINT the driver's return was −2 and child statuses −2, 23 and −9 were visible. The ignored interrupt required cleanup. The same partial markers yielded 18 passed, 1 failed and 53 unrun. Full markers with child exit 0 or 23 retained 72 passes and driver −2. Missing, empty and malformed progress with child exit 23 each gave unknown packaged totals, 415 known native passes and driver −2.
- fast.py exercised the wait helper with a C signal handler 30 times per interpreter. Every run retained exit 23 and driver −2. These are bounded timing samples.
- On 3.13.5 compiled.py injected SIGINT after the freshly compiled paired C++ child's final checks. Reaped child 23, driver −2, both diagnostics visible, 487 passes, no forwarded records. The probes found no surviving driver group.
- The clean typed control and final proposal each passed 388 C, 27 Python and 72 packaged checks offline, exit 0. The final archived clean probe verified 36 direct and 36 paired, 32 records and LLVM 18 package digest 0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10. Binary forwarding held for three zero exits, two nonzero exits and launch failure.
- The archived acceptance probe on the proposal gave 415/0/72 for missing and same-size corrupt runtime input, 452/1/35 for simultaneous skip and automatic fixture failure, 487/0/1 for skip only, all exit 1. With the extra test enabled it passed 488, exit 0. Counts are passed/failed/unrun.

A valid shortened marker prefix remains ambiguous. Partial counts describe retained markers under the existing convention. No proof of arbitrary timing, repeated signals, interruption before launch completes, custom Python methods, hosted checks, static types, integration or actual play.

## Repeat

Verify this directory's SHA256SUMS. Read and follow the [archived paired recipe](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/README.md) on a fresh private x86-64 Linux #16 b4e52f65 checkout. Both original lists (77 and 5 entries) matched #1. Use the paired overlay then invalid-progress from a38eea97, paired-v7, paired-v7-v9 and the standalone v9 type supplement from 19cf1662 in order at strip level 1, zero fuzz. Retain the backup in the disposable tree only. Leave optional moves and standalone full patches out. Keep the typed control separately. Prepare using the verified 12-file cache and LLVM 18 as in paired/PORTABLE.md. Here setup ran on the typed tree after the offline inputs check. RecompModTool matched the archived digest.

Use unprivileged execution, no credentials or game files, private HOME and TMPDIR, umask 077, core dumps off, assertions enabled and external denial of socket creation throughout. Use absolute PATH and LD_LIBRARY_PATH for the verified toolchain, LLVM=18. Inspect these files before removing the final .txt from working copies under the outer build/. Make a fresh typed copy at build/paired without generated objects, package or prior test executables. Keep its verified cache and local packaging tool.

From the outer root under those controls, run the following. The outer timeout must allow each probe's own timeout and cleanup. The archived clean.py, buffer.py and acceptance.py probes run as in the v9 receipt with this proposed build/paired.

    patch -d build/paired --batch -F0 -p1 -i "$PWD/build/paired-interrupt.patch"
    make -s -C build/paired test
    python3 -IBS build/group.py build/paired
    python3 -IBS build/fast.py build/paired
    /usr/bin/python3 -IBS build/compiled.py build/paired

Repeat group.py and fast.py under the second interpreter. For the failing control run group.py against untouched typed v9. No signal probe should be launched outside these isolated conditions. The group witness substitutes package preparation after native tests. The compiled witness changes only a temporary fixture and observes the real package path.

Verified after patch reapplication, same source bytes as tested.

    a4e43211d2168af67d037f8cfb2db202292fbff158e69036474766a6b3c53cd8  tools/live.py
    a77dec1d3511e9329634b8cb72c52d6326dd1904ae108c9bfe49249742202d52  tests/test_results.py
