# Building the observer

Use a clean checkout on x86-64 Linux. No game installation, ROM, assets, saves,
decompilation headers or other mods are needed. Work from the repository root.

## Prerequisites

The reference build used Debian 13 with GNU Make 4.4.1, GCC and G++ 14.2.0,
Python 3.12.14, curl 8.14.1, binutils 2.44, Info-ZIP 3.0 and UnZip 6.0.
It used Debian's `clang-19` and `lld-19` packages, both version
`1:19.1.7-3+b1`. The compiler needs a MIPS backend. These are local host tools.
The project itself requires no system installation or Python packages.

On Debian 13 the package names are `build-essential`, `python3`, `curl`,
`ca-certificates`, `zip`, `unzip`, `clang-19` and `lld-19`. The native tests
alone need only Make, a C11 compiler and Python with the standard library.

The [CI workflow](../.github/workflows/observer.yml) uses the
[Ubuntu 24.04 runner](https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md)
and its preinstalled Clang and LLD 18. To use those tools, run `make package LLVM=18`.
Different compiler versions can yield different hashes. Full and selected
packaged-hook runs use `LLVM=18 python3 -B -m tools.live`, which builds and
verifies the package before running it. Other selections still run the package check.

## Steps

1. Run `make test` for the offline observer fixtures and the build input and
   package checks on synthetic data. This also tests the [trial tools](party-trial.md).
2. Run `make setup` to prepare `build/RecompModTool`. The first run uses
   HTTPS to fetch four source archives and two symbol tables. It verifies
   each file's length and SHA-256 before use, including on a cache hit.
   The C++20 build uses the sources of the upstream RecompModTool,
   N64RecompElf and fmt targets directly. No install scripts run.
3. Run `make package` to compile and link the big-endian MIPS II observer,
   check its game references, run RecompModTool and verify its output.
   Success prints the SHA-256 of `build/trinity_ai.nrm`. Repeat this step
   after changes to the observer. No network access is needed.

Keep `build/` private to this checkout. A fresh setup can reuse only the
six files in `build/cache/` from another build. If verification fails,
check the upstream source and remove the affected cache file before retrying.
An upstream archive repack can change its hash even at a fixed commit.
Review the contents before changing any pin.

## Provenance

The [hook evidence](hook.md#evidence-for-the-four-hooks) links the Trinity
v0.2.4 guide, MP3 revision, symbol tables and runtime. MP3 also points to the
[engine guide](https://github.com/n64hub/mario-party-engine/blob/5db4098d9d7a5f22ce5c5703620d03d6567ca03f/docs/mods.md).
The runtime's N64Recomp gitlink fixes the packager sources.
[tools/setup.py](../tools/setup.py) records those exact downloads, including
N64Recomp's ELFIO, fmt and toml++ gitlinks.

MP3's own [recompiler build](https://github.com/n64hub/mario-party-3-recomp/blob/a81185b6300418ba51a88c64770a8241353b7379/tools/build_n64recomp.sh)
applies the N64Recomp-browser patch pinned in [the LiveRecomp test](../tools/live.py)
for its CLI and RSP tools. We build RecompModTool from the unmodified runtime
pin. For this observer, a comparison build with that patch yielded identical
bytes for all three package entries. The patch changes offline C generation,
including the debug call name (`__osRdbSend_recomp`). That separate diagnostic
path is outside the mod build. Desktop Trinity loads the packaged MIPS code.

## Which revision to use

Use [Trinity v0.2.4](https://github.com/n64hub/mario-party-trinity-recomp/releases/tag/v0.2.4)
for the [desktop check](hook.md#one-local-check). The table follows Trinity's
MP3 gitlink, then MP3's engine gitlink.

| Trinity | MP3 | Mario Party engine |
| --- | --- | --- |
| [v0.2.2 minimum](https://github.com/n64hub/mario-party-trinity-recomp/tree/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/lib) | `48c65bec` | `d65d2baf` |
| [v0.2.3 release](https://github.com/n64hub/mario-party-trinity-recomp/tree/9986d1172a5f33fa466df3746eae1878816fe6ab/lib) | `a81185b6` | `5db4098d` |
| [v0.2.4 release](https://github.com/n64hub/mario-party-trinity-recomp/tree/230ef25d54059cd14c2aef6ddd14792053bc2c85/lib) | `a81185b6` | `5db4098d` |

All three have the same MP3 function and data tables, game source revision,
N64ModernRuntime and N64Recomp-browser pins. The [launcher](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/runtime-patches/launcher.patch#L9-L15)
uses `mariopartytrinity`. These inputs and the unchanged fork interface let
the manifest keep `minimum_recomp_version = "0.2.2"`.

Trinity's board patch differs across the three revisions. The v0.2.3 changes
track guest results at party end. The v0.2.4 [guest shop change](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L2467-L2522)
moves [the save marker](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L14584-L14588)
down 56 lines. The marker remains byte 17 with value 0x80 for Chilly Waters. These are
source checks only. The local check remains open for actual play.

## What the checks prove

[tools/verify.py](../tools/verify.py) checks the input paths in `mod.toml` before
invoking the packager. It verifies the linked game symbols, Trinity target,
section bounds, selector import, debug call destination, four [hook targets](hook.md)
and their ELF callbacks, zero replacements and the exact three files produced
by the packager. It rewrites ZIP metadata
to omit local user IDs and timestamps, checking the payloads again.
To inspect the result, run `unzip -l build/trinity_ai.nrm`. Expect only
`mod.json`, `mod_binary.bin` and `mod_syms.bin`. The latter is the observer's
own relocation and hook metadata. The MP3 symbol tables stay in the cache.

A matching hash on repeated builds verifies reproducibility for that toolchain.
The [LiveRecomp test](live.md) independently resolves the debug call against the
pinned function table and runs the packaged hooks with invented
state. Only a local play check can establish runtime compatibility and event accuracy.
