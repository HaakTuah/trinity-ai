# Checking the packaged hooks

After [setup](build.md), run `python3 -B -m tools.live` from the checkout root.
Use x86-64 Linux with 4 KiB pages, GNU patch (tested with 2.8), and support for
just-in-time compilation. Run only in a trusted checkout. This test executes
native code. It takes no path to a mod or game.

The [CI workflow](../.github/workflows/observer.yml) requires this test on
full runs and whenever `tests/live.cpp` is selected. To match its compiler
choice, run `LLVM=18 python3 -B -m tools.live`. A local build can stop at
`make package` if only the mod is needed.

[The driver](../tools/live.py) runs a fresh `make package` and checks its
printed digest against the package in memory. It uses the packaging tool's
N64Recomp source, applies MP3's pinned N64Recomp-browser patch and adds two
gitlinked libraries, Rabbitizer and SLJIT. It also verifies three files from
[N64ModernRuntime](https://github.com/N64Recomp/N64ModernRuntime/tree/cdf5abbd5026fef5c364c676e4667c45e42b6863).
These are its GPLv3 `COPYING`, `librecomp/src/mod_hooks.cpp` and
`librecomp/src/print.cpp`. The driver checks each download and cached copy
by size and SHA-256. Only the temporary test build uses this code.

## Direct callbacks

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

## Paired automatic dispatch

[Three original fixtures](../tests/guest.hpp) implement an invented MIPS turn.
The outer function calls an arrow counter and a selector, then stores two
destination bytes. The last instruction before each return has a visible
effect. The selector sets its result there, overwriting a deliberately
invalid value. Nested and sibling calls exercise overlap. Each overlap is
followed by a supported turn to check recovery.

[The comparison](../tests/automatic.hpp) compiles these functions twice
through the same LiveRecomp code. The control has no hooks and cannot access
the mod page. The second compilation uses the package's four validated hooks.
A synthetic slot map stands in for the loader. The generated instructions
trigger the runtime dispatch, selector result and debug writer. The test
supplies declarations for a single mod and omits unrelated platform code,
export discovery and ordering between mods.

At each address expect 18 paired turns. Both runs start each turn with the
same registers, stack and game memory. Their guest call order, final CPU
context and all 8 MiB of synthetic game memory must agree. Each callback
must restore registers and leave game memory untouched. The observer keeps
its own state between turns. Only the instrumented runs of the eight
supported turns may emit a line, checked byte for byte.

To check that a missing hook fails this comparison, in a disposable copy
insert `in.return_func_hooks.erase(index.at(SELECT));` just before
`auto hooked = compile(guest, in);`. Rerun the command and expect a failed
`dispatches` assertion. Discard that copy.

This exercises generated hook placement on the fixtures. Trinity's loader,
game timing, console routing and the outcome of a real move still require
the [local play check](hook.md).
