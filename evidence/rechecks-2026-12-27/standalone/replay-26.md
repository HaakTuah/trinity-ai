# Offline replay for standalone #26

Use a fresh, private Linux checkout at `fe04a9a4dcea7472159353ccff6d298c3c0b5aed` with the text files named by `build/receipt-26.sha256` under the ignored `build/` directory. Start each block in the checkout root. Bash, Git, GNU patch, GNU Make, a C11 compiler and stock CPython suffice for the first two blocks. All probes use synthetic data. The files in this folder are local experiments.

## Reconstruct each stage

```bash
set -euo pipefail
umask 077
rev=fe04a9a4dcea7472159353ccff6d298c3c0b5aed
test "$(git rev-parse HEAD)" = "$rev"
sha256sum -c build/receipt-26.sha256
mkdir -p build/tmp
export TMPDIR="$PWD/build/tmp"
make --silent test
for v in v5 v6 v7 v8 v9
do
  file="proposal-26-fe04a9a4-$v.patch"
  git apply --check --whitespace=error "build/$file"
  mkdir "build/$v"
  git archive "$rev" -- tools tests src Makefile checks mod.ld mod.toml | tar -xf - -C "build/$v"
  (cd "build/$v" && patch --batch -s -F0 -p1 -i "../$file")
  make --silent -C "build/$v" test
done
cp -r build/v5 build/from-v5
(cd build/from-v5 && patch --batch -s -F0 -p1 -i ../delta-26-v5-v9.patch)
for f in tools/live.py tools/results.py tests/test_results.py
do
  cmp "build/from-v5/$f" "build/v9/$f"
done
```

## Portable evidence

```bash
set -euo pipefail
export TMPDIR="$PWD/build/tmp"
python3 -B build/replay.py build/v5
python3 -B build/registry.py build/v9
for py in python3 /usr/bin/python3
do
  "$py" --version
  "$py" -B build/prove_final.py
  "$py" -B build/replay.py build/v9 --check
  "$py" -B build/check_methods.py build/v9 --check
  "$py" -B build/guard_cases.py build/v9
  (cd build/v9 && "$py" -B -m tools.results)
done
```

The two interpreters here were 3.12.14 and 3.13.5. The replay replaces package preparation and compilation with a tiny ZIP and an executable Python child. It observes process exits through the real driver, real C assertions and two synthetic discovered Python methods. The `--check` argument requires the corrected outcomes. Earlier stages can be observed without that argument. `registry.py` compares the full suite to an isolated one-method fixture using `--with-native --unprepared`. `prove_final.py` puts only the final result tests over each earlier runner in a temporary copy and expects earlier runs to fail. `guard_cases.py` tests method binding directly. `check_methods.py` uses real native command exits.

## Standalone C++ checks

Supply the nine already cached files named by `tools.setup.TABLES`, `tools.setup.SOURCES`, `tools.live.EXTRA` and `N64Recomp.patch` in `build/pins/`. Use the project's x86-64 Linux prerequisites with Clang 18 and LLD 18 available under their normal versioned names. The verified run used 18.1.8. Nothing here fetches inputs. The cache helper copies regular files only, verifies all nine pins and substitutes a local digest check for the setup download function. The production driver's verification remains in force. Run these commands after the first block.

```bash
set -euo pipefail
umask 077
ulimit -c 0
export TMPDIR="$PWD/build/tmp" LLVM=18
mkdir build/package
git archive HEAD -- tools tests src Makefile checks mod.ld mod.toml | tar -xf - -C build/package
(
  cd build/package
  python3 -B ../offline_inputs.py ../pins
  make --silent package
  python3 -B -c 'exec(open("../instrument.py").read())'
  sha256sum build/trinity_ai.nrm tests/live.cpp
)
for v in v7 v8 v9
do
  cp -r build/package "build/package-$v"
done
python3 -B build/verify_cpp.py build/v5 --before --quick
python3 -B build/verify_cpp.py build/v6
python3 -B build/verify_cpp_v7.py build/v7
python3 -B build/verify_cpp_v8.py build/v8
python3 -B build/verify_cpp_v9.py build/v9
```

`instrument.py` adds fault points only to a scratch C++ translation unit and restores the source after compilation. The nine fixture rows per stage use the same executable in place of the final compile step, or omit it for the launch failure. The clean row invokes `python3 -B -m tools.live --with-native` directly and recompiles the original source. Only v5 used `--quick`, omitting that last row. The verifier variants differ in the isolated package directory and expected Python methods, respectively 21 for `--before`, then 23, 24, 25 and 26. Each verifier checks the package digest and the per-suite and overall counts. Compiler path information may change the scratch executable's hash. The verified package is the reproducible build product.
