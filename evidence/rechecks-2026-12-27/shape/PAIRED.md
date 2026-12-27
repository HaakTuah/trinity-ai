# #16 paired runner against the #27 map, 2026-12-27 UTC

**Use the header variant for a future combined change.** It records the harness's ownership of `tests/automatic.hpp`. The two map patches are independent alternatives against the exact #27 map. Neither belongs on #27 alone. No baseline changes.

The paired v9 runner with the type supplement was overlaid on #16 `b4e52f65143d5ae920364cff91db03074d42e219`. Only the nine project files listed below differed before substituting maps. No generated backup or build outputs were copied. The explicit comparison base was `7709cab3d9f9e52b69f04e328057a76b4b17efde`.

| Map applied to these sources | Direct shape | Copies wrapper | Trial-only selection | System for automatic.hpp |
| --- | --- | --- | --- | --- |
| #27 at `a59daee8e89da5f19fd2a677d9c547ec15c02a99` | 1, two findings | untested | 5 files | tests |
| Minimal | 0, 39 functions and 71 imports | 0, 11 passed | 6 files | tests |
| Header variant | 0, 39 functions and 71 imports | 0, 11 passed | 6 files | live |

Pyright 1.1.414 read nine files with zero errors on the paired sources. The initial direct types check exited 0 and both candidate wrappers reported the same result. Both wrappers produced the same output. Local Node was v24.22.3. Lychee, zizmor and actionlint were unavailable. No hosted run, native compilation or packaged trial was part of this comparison.

## Scope of the checks

- The exact #27 map left `tools/results.py` outside all systems and rejected `tests/test_results.py` importing `tools/live.py`. Both alternatives restore #26's six proof entries and tests → live. Both declare a separate tools-domain results system with no dependencies on other project systems and allow live → results. The header variant adds just one more path to live.
- Shape checked nine Python files. Adding `import fcntl` in one file at a time gave exits 1 in the reporter, 0 in the live driver and 1 in the reporter test on both alternatives. The #27 map also flagged fcntl in the reporter and its test, despite the two existing failures. The driver added no finding.
- The header variant let an unlisted `import termios` through the reporter. A reporter import of live failed for an undeclared edge and a cycle. A direct import of results from its test failed for an undeclared edge. The current test reads results via `from tools.live import results` (line 14). If the test changes to import results directly, reassess that edge.
- `tests/live.cpp:152` includes `automatic.hpp`, which includes `unistd.h` at line 5 and uses `pread` at line 94. The longest path wins (`core/scripts/shape-survey.mjs:39–46`). The header stays a test in all maps. No reader parsed the C++ driver, either header, the turn list or the C observer. Adding `#include <sys/mman.h>` to automatic.hpp under either candidate or to guest.hpp under the header variant left the successful shape output byte-identical. This map records ownership but cannot establish native portability.
- `select-reach.mjs` was called with one changed path at a time. A change only to `tools/party_trial.py` left out `tests/test_results.py` under #27. Both alternatives selected that file too. An automatic.hpp-only change always selected all nine test paths. The #16 workflow still lacks the explicit results-test condition in #26. A selected file does not prove execution.

## Replay

Use the same offline prerequisites, hashes, direct shape, Python types and wrapper commands as in the standalone comparison. Start a disposable clone at the #16 commit above. Copy only the following verified paired files to the matching relative paths. The values are SHA-256.

```text
d87464e4059957951e0a08e68668fa09d9207a086d9f3ae5919a995580aa6e2e  tools/live.py
d0a879de88dcf2b2724dffb77c2db22f6a4f44088177707bbbe0e01d762f77de  tools/results.py
fd912cbf6dc7e184ace4f25694f501159b791e85d40abd413c44de2d71fa2b06  tools/setup.py
ac67013d1067f1a111f892900b44cc2c3b99248ab0ceabf653c3729d5b9f2319  tests/automatic.hpp
4b0ba44808c0ee876375f07659b281b765a96115b446e02bf9f28100600413e8  tests/live.cpp
7b463563664194f64e4f51456caf4c2cb6a3b234260ed9023069cda88fc80e23  tests/test_results.py
78a356486660710a01e824aebe45b4bbdb476fe9bd4e57d4de399786efec4df3  tests/turns.inc
cbbea8290affddbe5211447f5f9e586428a09392415ecc2ac68cb6e79615a433  checks/licences-audit.json
cab3db14ca0c9db9221b64f792fd3fc3e28e5c1edb1baab8a62a54ef566eae1a  Makefile
```

With PATCHES pointing to the verified inert text files and #27 available locally, prepare the three configs in the private parent of the disposable clone.

```sh
git show a59daee8e89da5f19fd2a677d9c547ec15c02a99:checks/shape.json > ../map27.json
cp ../map27.json checks/shape.json
git apply "$PATCHES/proposal-map27-paired.patch.txt"
cp checks/shape.json ../map-merged.json
git apply --reverse "$PATCHES/proposal-map27-paired.patch.txt"
git apply "$PATCHES/proposal-map27-paired-header.patch.txt"
cp checks/shape.json ../map-header.json
python3 -IB "$GUARD" node --input-type=module -e "$(cat "$PATCHES/map-survey.mjs.txt")"
```

For each direct check copy just its map to `checks/shape.json`. Test each negative example separately, restoring the source between runs. The survey prints counts, then path, system, domain, reader, test membership, selection size, inclusion of test_results.py and inclusion of live.cpp.

```text
346020a88639b60d93a61aa74984d9081c6d999bbfb888ae8bf1054bcd80bf1c  proposal-map27-paired.patch.txt
ff82eef60e853f38d3ce8d5eb75e70c8e909a3a8b37d7d9334b5a4d2fec90e64  proposal-map27-paired-header.patch.txt
1f08feb0ca5ec288e7673b01af00c456c45a7050bbce7e02aa0e400e6db116d2  map-survey.mjs.txt
69c1776f434a61a6d59d8ad2402334f8cd37a5e8b471ebcf7190004ba507bc6e  map27.json
53d826fe7ddc5a4deb2803433abcde6bcdfe0cde80d2d78a7718040b256fa08a  map-merged.json
eea4db11d02b09172ccd26db01d475de3360f857831c13b8dc6fcdcb3fd66cd0  map-header.json
81200db16369ee8fd2c4495f054b50ead875df1227ad577abf6b47c7ba76c1b6  both candidate wrappers, merged stdout and stderr
```
