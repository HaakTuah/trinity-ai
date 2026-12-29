# Independent paired child-status checks · 29 December 2026

Local Linux evidence only. Keep command exit and test counts separate. Three findings block relying on this proposal for all child exits.

## Findings

1. **A failed child can yield command success.** On CPython 3.13.5, status.py.txt inserted a stderr witness and _exit(23) after the final checks in a temporary copy of tests/live.cpp. Each command compiled a fresh child. With default SIGCHLD, the CLI exited 1 and reported status 23. With SIGCHLD inherited as SIG_IGN across exec, it exited **0** with no failure diagnostic. All four runs reached the witness and printed 487 passes. This affects both typed v9 and the proposal. Linux discards the exit status under this disposition. CPython's Popen._try_wait substitutes zero on ChildProcessError, which tools/live.py lines 141 and 150 accept. Check that child status is collectible before launching any checks or fail explicitly.
2. **A single interrupt can still hide a known exit.** On CPython 3.12.14 and 3.13.5, boundary.py.txt sent one SIGINT to its own isolated driver with a Python trace callback. The callback saw the actual wait result 23 immediately before tools/live.py line 150. The driver terminated by signal (−2), showing KeyboardInterrupt alone. Line 150 is outside the handler at line 142. This controlled boundary says nothing about frequency.
3. **A second interrupt bypasses cleanup.** On both interpreters, twice.py.txt used a synthetic child ignoring SIGINT. One driver SIGINT yielded child −9 and driver −2. Another during the grace wait at line 144 bypassed the kill and status note. The child still had its parent when it reached its voluntary exit 23 after one second. The driver returned −2 without the status. Executor shutdown joins the waiter, so a child that never exits could keep it blocked. The witness used an alarm and a timeout. No indefinite wait was attempted.

## Controls

The reviewed #16 source was b4e52f65143d5ae920364cff91db03074d42e219. Verified the 5 and 77 entries of the historical inventories against #1, the 12 copied cache inputs, four LLVM 18 package files and rebuilt RecompModTool. The five historical patches applied at strip level 1 with zero fuzz. The four typed source digests and both proposed source digests matched. Proposal inventory SHA-256 was 9b95763eb0b10ba176fc1162b7a4c80a8e9908529435f465dd00104d5a0c9a2f.

- The unmodified #16 native run passed 388 C and 10 Python checks. Typed v9 and proposal each passed 388 C, 27 Python, 36 direct and 36 automatic checks, exit 0, with 32 synthetic records. Package SHA-256 was 0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10. Each forwarded three binary payloads, withheld two and handled one simulated launch failure.
- The proposal passed all nine group rows on each interpreter. Partial trials retained 18 passed, one failed and 53 unrun. Missing, empty or malformed progress left 415 known passes with packaged totals unavailable. On 3.13.5 the control hid all eight interrupted statuses. The proposal's compiled witness on 3.13.5 gave child 23, driver −2, 487 passes, both diagnostics and no forwarded records.

## Reproduction

Use the proposal recipe and its controls, including an unprivileged private Linux checkout, verified offline inputs and toolchain, external socket denial, no credentials or game files, private HOME and TMPDIR, umask 077, core dumps disabled and Python assertions enabled. Keep typed v9 at build/trial and the proposal at build/paired. Run from the outer checkout after inspecting and verifying these files under build/review. Each probe expects its named defect. Signal probes target only their own fresh session's driver.

    for tree in build/trial build/paired
    do
        timeout -k 10s 265s /usr/bin/python3 -IBS build/review/status.py.txt "$tree"
    done
    for py in python3 /usr/bin/python3
    do
        timeout -k 8s 20s "$py" -IBS build/review/boundary.py.txt build/paired
        timeout -k 8s 20s "$py" -IBS build/review/twice.py.txt build/paired
    done

No claim about arbitrary signal timing, launch interruption, static checks, hosted runs, integration or actual play.
