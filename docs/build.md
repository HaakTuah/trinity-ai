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
v0.2.2 guide, MP3 revision, symbol tables and runtime. MP3 also points to the
[engine guide](https://github.com/n64hub/mario-party-engine/blob/d65d2baff41c6238f7f48b7d219d63a97e6fca7e/docs/mods.md).
The runtime's N64Recomp gitlink fixes the packager sources.
[tools/setup.py](../tools/setup.py) records those exact downloads, including
N64Recomp's ELFIO, fmt and toml++ gitlinks.

MP3's own [recompiler build](https://github.com/n64hub/mario-party-3-recomp/blob/48c65bec0db46eff507587474e1918a7e0d1d8c6/tools/build_n64recomp.sh)
applies the N64Recomp-browser patch pinned in [the LiveRecomp test](../tools/live.py)
for its CLI and RSP tools. We build RecompModTool from the unmodified runtime
pin. For this observer, a comparison build with that patch yielded identical
bytes for all three package entries. The patch changes offline C generation,
including the debug call name (`__osRdbSend_recomp`). That separate diagnostic
path is outside the mod build. Desktop Trinity loads the packaged MIPS code.

## Which revision to use

Build against **v0.2.2**. On 2026-12-26 at 05:57 UTC Trinity published
[v0.2.3](https://github.com/n64hub/mario-party-trinity-recomp/releases/tag/v0.2.3).
The release and development snapshots below point to the same MP3 revision
but are distinct Trinity commits.

| Trinity | MP3 | Mario Party engine |
| --- | --- | --- |
| Target v0.2.2 (`7e47bd0d`) | `48c65bec` | `d65d2baf` |
| [v0.2.3 (`9986d117`)](https://github.com/n64hub/mario-party-trinity-recomp/tree/9986d1172a5f33fa466df3746eae1878816fe6ab/lib) | [`a81185b6`](https://github.com/n64hub/mario-party-3-recomp/tree/a81185b6300418ba51a88c64770a8241353b7379/lib) | `5db4098d` |
| [Development (`3da3cffb`)](https://github.com/n64hub/mario-party-trinity-recomp/tree/3da3cffbe60d236e5a1749c3cde8e75a6410ad17/lib) | `a81185b6` | `5db4098d` |

Both MP3 symbol tables have identical Git blob IDs across these revisions.
MP3's game source, N64ModernRuntime and N64Recomp-browser pins also match.
But v0.2.3 changes Trinity's mod guide and `mp3-patches/boards.c`. Even
though the game ID and the board lines cited in the hook evidence still
match, the different engine and patches need a separate compatibility review.

## Reviewing the pins

[Dependabot](../.github/dependabot.yml) covers Actions. At each version review
use a trusted checkout with its own clean, verified `build/cache/` from
setup and the packaged-hook test. Keep the reference cache intact. Never run
unreviewed candidate code. This offline check intercepts each driver's
download requests and skips extraction, compilation and installation.
It checks each file against the existing cache, the symbol paths against
`mod.toml` and source revisions against the [licence audit](../checks/licences-audit.json).

```sh
python3 -B - <<'PY'
import json, tomllib
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from tools import setup, live, verify

inputs = tomllib.loads(Path('mod.toml').read_text())['inputs']
verify.verify_inputs(inputs)
tables = [inputs['func_reference_syms_file'], *inputs['data_reference_syms_files']]
if sorted(tables) != sorted(str(setup.CACHE / name) for name in setup.TABLES):
    raise SystemExit(f'Reconcile TABLES with {tables} in mod.toml.')

entries = json.loads(Path('checks/licences-audit.json').read_text())['entries']
audit = [(e['name'], e['version']) for e in entries if e['kind'] == 'tool' and 'version' in e]
cache, files, pins = set(setup.CACHE.iterdir()), {}, set()

def receipt(url, path, size, digest):
    if path not in cache or files.setdefault(path, url) != url:
        raise SystemExit(f'Review missing or conflicting input {path.name}.')
    setup.check(path, size, digest)
    for repo, rev in audit:
        archive = url == f'https://codeload.github.com/{repo}/tar.gz/{rev}'
        raw = url.startswith(f'https://raw.githubusercontent.com/{repo}/{rev}/')
        name = repo.split('/')[-1] + '.tar.gz' if archive else url.split('/')[-1]
        if raw and repo == 'N64Recomp/N64ModernRuntime':
            name = 'runtime-' + name
        if (archive or raw) and path.name == name:
            pins.add((repo, rev))
            print(path.name, size, digest, url)
            return
    raise SystemExit(f'Review path and audited origin for {path.name} at {url}.')

setup.fetch = live.fetch = receipt
with TemporaryDirectory() as tmp, patch('tarfile.open'), patch('subprocess.run'), patch.object(Path, 'replace'):
    with patch.object(setup, 'print', create=True):
        setup.setup()
    live.sources(Path(tmp))
if extra := cache - files.keys():
    raise SystemExit(f'Review unexpected cache files {extra}.')
if stale := [row for row in audit if row not in pins or audit.count(row) != 1]:
    raise SystemExit(f'Review duplicate or unused audit rows {stale}.')
print(len(pins), 'source pins,', len(files), 'verified files')
PY
```

Each request prints its cache name, length, SHA-256 and source URL.
Shared archives appear twice. Review full paths and compare each commit
with the gitlink (submodule commit) in its parent. Start at the target's
`docs/mods.md`. Repeat separately for the [latest release](https://github.com/n64hub/mario-party-trinity-recomp/releases/latest)
and development head. Follow Trinity's `lib/` to MP3, MP3's `lib/` to the
engine, game source, browser patch and runtime, then the runtime to
N64Recomp and its `lib/` dependencies, including Rabbitizer and SLJIT.

Compare both `syms/` blobs, the patch and other raw files at those pins.
Record differences, including missing or additional files. A cache match
alone cannot verify upstream contents or hooks. Keep the target and inputs
together until the hook evidence, build, packaged tests and local observation
support a change.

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
