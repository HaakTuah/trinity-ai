# Checking the packaged hooks

Use x86-64 Linux with 4 KiB pages, GNU patch (tested with 2.8), and support for
just-in-time compilation. Run only in a trusted checkout. This test executes
native code. It takes no path to a mod or game.

From the checkout root, prepare the [build tools](build.md) and test inputs
while connected.

```sh
make setup
python3 -B -m tools.live --prepare
```

Once both commands succeed, disconnect and run the checks offline.

```sh
python3 -B -m tools.live --with-native
```

This runs `make test` and the packaged checks together. Omit
`--with-native` for packaged checks alone. Each run rechecks the input
lengths and digests. If any file fails verification, [check the cache](build.md)
and repeat both preparation steps before retrying.

The [CI workflow](../.github/workflows/observer.yml) requires this test on
full runs and when it selects `tests/live.cpp` or `tests/turns.inc`. To match
its compiler choice, run `LLVM=18 python3 -B -m tools.live`. A local build can stop at
`make package` if only the mod is needed.

[The driver](../tools/live.py) runs a fresh `make package` and checks its
printed digest against the package in memory. It uses the packaging tool's
N64Recomp source, applies MP3's pinned N64Recomp-browser patch and adds two
gitlinked libraries, Rabbitizer and SLJIT. Only `--prepare` downloads the patch
and these two libraries. The driver builds the test in a temporary directory.
Nothing from this test goes into the mod.

The totals count native C assertions, discovered Python test methods and
one [registered turn](../tests/turns.inc) per load address. A skipped method
counts as not run. If a packaged trial aborts, that trial fails and the
remaining trials count as not run. Either outcome fails the command.

[The test](../tests/live.cpp) parses the package's actual symbol and code
segments and compiles its MIPS functions with LiveRecomp. It checks four
distinct [hook targets](hook.md) by overlay, function address and entry or
return. It resolves the debug call by section and offset and the selector
import by dependency and name. Two substitutes supply the saved return
register and collect output bytes using the runtime's calling convention.

Expect eight CPU records and ten silent controls at each of two load
addresses. The controls cover a human, another board, a guest marker, an
untagged board, one and three arrows, two invalid selections and two patterns
of overlapping fork calls. Calling
the outer return twice must still yield only one record. Synthetic game RAM
is read-only during every hook. A marker at the random seed address must
survive unchanged. Only the test stack and current mod page stay writable
in the simulated address space.

The test invokes callbacks directly with invented state. It cannot verify
Trinity's loader, hook timing, actual debug output or the result of a move.
Use the [local play check](hook.md) to verify those in a party.
