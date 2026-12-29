# Standalone #26 · Prepared fixture check for #18

29 December 2026. The clean command passed all 455 checks. An invalid Python teardown and a failed packaged trial were both counted. Fixing just one kept the command red.

| Run | Python | Direct | Overall | Synthetic records | Driver exit |
| --- | --- | --- | --- | ---: | ---: |
| Original candidate | 31/0/0 | 36/0/0 | 455/0/0 | 16 | 0 |
| Both faults | 31/1/0 | 25/1/10 | 444/2/10 | 13 | 1 |
| Teardown fault only | 31/1/0 | 36/0/0 | 455/1/0 | 16 | 1 |
| Child fault only | 32/0/0 | 25/1/10 | 445/1/10 | 13 | 1 |
| Both repaired | 32/0/0 | 36/0/0 | 456/0/0 | 16 | 0 |

Counts give passed, failed and unrun. All five runs include 388 passing C assertions. The four probes each add one Python method. Its body ran once. An async function declared through `partialmethod` as `tearDown` triggered the fixture diagnostic without a coroutine warning. Its synchronous counterpart ran once.

The [probe](direct.py.txt) compares each C++ trial’s eight arguments and load address with all 18 distinct [rows](https://github.com/HaakTuah/trinity-ai/blob/fe04a9a4dcea7472159353ccff6d298c3c0b5aed/tests/turns.inc) at each of `0x81000000` and `0x81200000`. It checks the order of trial entries and flushed markers independently of the driver’s selection and count functions. In the fault runs the child exited 23 inside trial 26, seat 2 and pick 1 on the second base. All 18 first-base rows and seven second-base rows completed. Row eight opened and ten never started. The driver exposed status 23 and exited 1.

## Reproduction

Use the [offline archive](https://github.com/HaakTuah/trinity-ai/tree/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27) at #26 head `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. Verified all 77 archive entries and 22 standalone entries. In a fresh `build/final` apply only standalone v9, its types supplement and the fixture patch with strip level one and zero fuzz. Fixture patch SHA-256 is `63c800dd9efaf895384151e8cc4baadf1166d4054a3a28d9c90a54b0ce40ddcb`.

Use the archive’s unprivileged offline conditions with a private home and temporary folder, an empty starting environment, core dumps disabled and test assertions enabled. Stage the nine verified cache files at `build/pins` or supply their folder directly to the helper. #26 retains MP3 `48c65bec`. Its two table lengths and hashes match main’s `a81185b6`. No paired runtime files. Tested with CPython 3.13.5, GCC 14.2.0 and Clang/LLD 19.1.7 on x86-64 Linux. Put the probe at `build/review/direct.py.txt`.

```sh
set -eu
export LLVM=19
(
  cd build/final
  make --silent test
  python3 -IBS ../offline_inputs.py ../pins
  python3 -BS -m tools.live --with-native
)
python3 -IBS build/review/direct.py.txt
```

The clean command freshly built the 3,676-byte package. All four probes rebuilt the package and child in a disposable copy and checked the same package digest. SHA-256 was `cb0bece29ade9fc3a0c86fe1fc38569736c80eff95b4e3e26a40f01c9ff0eade`.

This measures standalone direct callbacks with synthetic data. It leaves late-bound fixtures, interrupts, paired comparisons and desktop behavior unverified.
