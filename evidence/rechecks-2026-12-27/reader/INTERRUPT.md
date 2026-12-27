# Standalone #26 recovery, types and group interrupts

27 December 2026 UTC · Local Linux checks with CPython 3.12.14 and 3.13.5.

At `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` all 22 SHA-256 entries matched after restoring the archived v5 file. Each full patch from v6 through v9 yielded the same source as v5 plus its matching delta. Native totals from the base through v5–v9 were 401, 409, 411, 412, 413 and 414.

On both interpreters, original v9 and v9 plus the type supplement each passed 388 C assertions and 26 Python methods, 20 portable replay checks, nine CLI cases and 23 binding and outcome checks. The supplemented slot witness rejected both methods with exit 1. The ordinary body ran. The generator body never ran. This checks behavior only.

## Group interrupt

Both revisions and interpreters gave these results. Every row retained the 414 native passes. Trial triples mean passed, failed and unrun. Negative two denotes a process terminated by SIGINT.

| Child response | Markers | Child exit | Driver exit | Trials | Driver diagnostic |
| --- | --- | ---: | ---: | --- | --- |
| No signal, exit 23 | 18 pairs and a start | 23 | 1 | 18/1/17 | status 23 |
| Default SIGINT | 18 pairs and a start | −2 | −2 | 18/1/17 | KeyboardInterrupt |
| SIGINT handler exits 23 | 18 pairs and a start | 23 | −2 | 18/1/17 | KeyboardInterrupt |
| SIGINT handler exits 23 | missing, empty or invalid | 23 | −2 | unknown | KeyboardInterrupt and progress error |
| SIGINT handler exits 23 | 36 pairs | 23 | −2 | 36/0/0 | KeyboardInterrupt |

The group interrupt hid the separate status 23 in the driver's diagnostics. No interrupted command succeeded. The probe records the reaped child's return separately from the driver. It checks exit codes and counts. Inspect the printed status and interrupt flags to compare diagnostics. This tests one synchronized signal with a synthetic package and child. Other timing, the packaged C++ test and game behavior remain untested here.

## Repeat

Use a trusted, private disposable Linux checkout with network denial, no credentials, an unprivileged user, core dumps off, private temporary directories, assertions enabled and an executable build directory. Inspect each script first. Restore only working copies by removing the last `.txt`. Follow the standalone replay through the first two blocks, including its 22-file digest check. Put the type supplement, this probe and the reader's binding witness in `build/`. Run from the checkout root.

```bash
set -euo pipefail
umask 077
ulimit -c 0
export TMPDIR="$PWD/build/tmp"
cp -r build/v9 build/typed
(cd build/typed && patch --batch -s -F0 -p1 -i ../proposal-26-v9-types.patch)
make --silent -C build/typed test
for py in python3 /usr/bin/python3
do
  (cd build/typed && "$py" -B -m tools.results)
  "$py" -IBS build/binding_witness.py build/typed
  "$py" -B build/replay.py build/typed --check
  "$py" -B build/check_methods.py build/typed --check
  "$py" -B build/guard_cases.py build/typed
  "$py" -IBS build/group_interrupt.py build/v9
  "$py" -IBS build/group_interrupt.py build/typed
done
```

Each driver starts a new session with a 15-second outer timeout. After real native checks finish, the driver verifies no other child remains. Its one synthetic child verifies its parent is its session and group leader before signaling that group. A Popen observer waits up to two seconds for the child after normal subprocess cleanup. The control first exposed a fixture error when input stubs affected native discovery. The final probe installs its stubs after native tests.

## SHA-256

```
aa414b0d648c59ac6ae6f01c9cf721fb9a8b0e49486cd887929df726d032235d  build/receipt-26.sha256
0d3ba04bccfc94ec2424ea9a9d6562543ec46e8d863c077c324a727d6b3e58fe  build/proposal-26-v9-types.patch
02c71ccf4b550ac09bc00f84b6b3d8e81210b61008d188e337930b915b33ce4e  build/binding_witness.py
7e6c8781f456e00ee645efa0302a1efcd5450cd45887c79fe45c1e0855e80acc  build/group_interrupt.py
4aa3ec9f96cc54c6d07b7dab2c5b3e13a9517824ba98d752c1253693d3f00812  build/typed/tools/live.py
d0a879de88dcf2b2724dffb77c2db22f6a4f44088177707bbbe0e01d762f77de  build/typed/tools/results.py
2d9c5a06c90ec9d4a218d8931c988cd263f609fa3be2f4d0dc97509e1188a3c6  build/typed/tests/test_results.py
```
