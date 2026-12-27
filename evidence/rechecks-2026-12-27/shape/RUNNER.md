# #26 standalone runner comparison, 2026-12-27 UTC

The v9 type supplement removed both new Pyright errors. All 414 native checks still passed. The original, v6 and v9 were tested independently on `fe04a9a4dcea7472159353ccff6d298c3c0b5aed`. The last row adds only `proposal-26-v9-types.patch.txt` to v9. Each cell starts with the child exit code.

| Local copy | Shape | Python types | Copies wrapper | make test |
| --- | --- | --- | --- | --- |
| Original | 0, 27 functions and 60 imports | 0, 9 files clean | 0, 11 passed | 0, 388 C and 13 Python |
| v6 | 1, process import | untested | untested | untested |
| v9 | 0, 37 functions and 68 imports | 1, two new errors | 1, only types failed | 0, 388 C and 26 Python |
| v9 with supplement | 0, 37 functions and 69 imports | 0, 9 files clean | 0, 11 passed | 0, 388 C and 26 Python |

## Findings

- v6 `tests/test_results.py:4` directly imports subprocess for a shell fixture. Shape rejected this import. V9 lines 238–259 simulate a child via the driver's existing subprocess module. This exercises reporting without launching the packaged child.
- v9 `tools/results.py:110` supplied `addError` a TypeError without a traceback (`reportArgumentType`). The bundled `_typeshed/__init__.pyi:324–325` accepts a complete exception triple or three None values. The supplement raises and catches the same error and passes `sys.exc_info()`. A separate slotted case with an empty successful method still counted as one failure, emitted a traceback through `addSuccess` and left no method in the instance dictionary.
- v9 `tests/test_results.py:111` assigned `case.runTest = run` (`reportAttributeAccessIssue`). The supplement uses `patch.object` with that same function. The identity assertion runs before the patch context restores the original method. The two-call and interruption assertions remain.
- Reversing the supplement restored all three v9 file hashes. Reversing v9 then left a clean checkout. No check, baseline or configuration changed.

Tests used Python 3.13.5. Pyright 1.1.414 targets Python 3.15 on all platforms in standard mode (`core/scripts/types.mjs:93`). The Python-specific config ran. There is no general types config. Node v24.22.3 differs from CI's 26.14.0 pin. Lychee, zizmor and actionlint were unavailable. Results apply to local working copies with an explicit base. No hosted check, installation or packaged run was performed.

## Reapply

Use a fresh private local clone at the exact head above, with both commits available. Keep the two patch files outside the clone and set PATCHES to their directory. Use the following steps for the last row. For plain v9, omit the supplement. For the original, omit both. V6, if available, applies alone.

```sh
set -eu
umask 077
ulimit -c 0
BASE=7709cab3d9f9e52b69f04e328057a76b4b17efde
test "$(git rev-parse HEAD)" = fe04a9a4dcea7472159353ccff6d298c3c0b5aed
test "$(git merge-base HEAD "$BASE")" = "$BASE"
test -z "$(git status --porcelain)"
V9="$PATCHES/proposal-26-fe04a9a4-v9.patch.txt"
FIX="$PATCHES/proposal-26-v9-types.patch.txt"
printf '%s  %s\n' 3be1e25826275e323fe3bdb6215ceee352bcb5681a0d98991e5bdb4c61bde778 "$V9" | sha256sum -c -
printf '%s  %s\n' 0d3ba04bccfc94ec2424ea9a9d6562543ec46e8d863c077c324a727d6b3e58fe "$FIX" | sha256sum -c -
git apply --check "$V9"
git apply "$V9"
git apply --check "$FIX"
git apply "$FIX"
git diff --check
```

Use only existing trusted `node_modules` copies under `core/.packages/`, `core/.packages/parser/` and `core/.packages/types/`. Verify matching manifests and locks, and installed package versions, addresses and integrity records. Linux omits optional Darwin-only fsevents.

Run each command separately under a 45-second supervisor in a credential-free environment with private HOME and TMPDIR. Use the reviewed external Linux guard denying socket and connect and put the verified Node directory first on PATH. Verify both hashes below before every run. Keep each exit even on failure.

```sh
export CORE_PACKAGES_UNREACHED=1 CORE_PRIVATE=false PYTHONNOUSERSITE=1
test "$(python3 -IB "$GUARD" node --version)" = v24.22.3
SHAPE_BASE="$BASE" python3 -IB "$GUARD" node core/scripts/shape.mjs
TYPES_BASE="$BASE" python3 -IB "$GUARD" node core/scripts/types.mjs
python3 -IB "$GUARD" node core/scripts/printer.mjs node core/scripts/checks.mjs copies --copies checks/copies.json --sizes checks/sizes.json --base "$BASE"
python3 -IB "$GUARD" make test
```

## SHA-256

Output hashes cover merged stdout and stderr. No raw logs retained.

```text
v6 patch             741039f65f5646f4e45581d4ac96f4f6dcc6b44a39cde9d579720c51dc1dd2b9
Node                 acbe4b8d9153b841ed0697cbfc4f93e767386620edb745ab9358306c0a6f31aa
offline guard        b8b1d84cec21127370f8dcb58bfce58101e55f73091387d343d775785d089121
original wrapper     6070d4af89f653360cb65488cfe66967e6f4d979a6726e370b2f898bda9c0db3
v6 shape             931127efb3e31161dfaae624fe61c2f92011a2b8d48f78b33045ff7e9c808ff1
v9 wrapper           074f4161d5b4c9181d3ce3ae9f7c5d07318cafcd6700995faa8494a359869afa
v9 shape             5747d03a8982e2ef3c01e445ff79e4714f913dfcc0cc4010fdb7b34faee05589
v9 types             1d8dd1e823ddd1d620683a296f9a2171e70a14eb2c2627f9d22a53cee951b116
supplemented wrapper 8a3cd5f750bf2e8e15ebc9cc95c09e537e7f35c7f792fb50d7ca4d0a582c0579
supplemented shape   aa683c206f4293a0753bce1299f1e717cce5a490476368f9f41e62847466bb0c
supplemented types   c27108da9da78f8e83c94cb557ab2214231ecda8301689adc79ed600d406a01c
both v9 make test    65dd56b08927f46e0e010dc288c6374c5800dbfbafe590bcc2e396162db8674a
```
