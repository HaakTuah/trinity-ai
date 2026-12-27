# Offline replay of the original 482-check evidence

These are portable notes for the earlier paired receipt, without the later
v7 supplement. Keep every original patch and probe unchanged. This route
is inferred from the inspected setup and driver. The recorded runs instead
used local compiler and cache manifests for additional verification.

Use trusted private x86-64 Linux with 4 KiB pages, JIT support, GNU patch,
Make, Python 3.13, GCC and G++, and a verified LLVM 18 toolchain. Disable
core dumps and use private HOME and TMPDIR under build/, umask 077, and
external network denial that rejects socket creation with PermissionError.
Apply it before every command, including setup. Keep credentials, game
files and logs out. Review source and paths before executing anything.

1. Verify the two patch and four probe digests in the original RESULT.md.
   The .txt suffix only wraps inert text. Preserve spaces and LF. Under
   build/trial in a fresh private checkout, materialize Makefile, mod.ld,
   mod.toml, src, tools, tests and checks from #16 at
   b4e52f65143d5ae920364cff91db03074d42e219. Apply only the overlay
   then invalid-progress with GNU patch at strip level 1 and zero fuzz.
   Confirm both Python driver hashes against the receipt. Retain the
   backup only as historical evidence.
2. Copy the twelve previously trusted, pinned plain files into
   build/trial/build/cache. Do not copy binaries. From build/trial, have
   the reviewed tools.live.inputs() check all sizes and digests using its
   default offline mode before setup. Stop on any failure. With network
   denial still active run make test, make setup and the Python module
   tools.live with --prepare. This replaces the local prepare.py step.
3. Place clean.py, edges.py, interrupt.py and python_cases.py directly in
   the outer build/ directory. From the outer checkout run each with
   python3 -IBS, giving it one directory argument. The probes put the
   argument's llvm/usr/bin first on PATH and use its
   llvm/usr/lib/x86_64-linux-gnu for shared libraries. For system LLVM
   already in /usr/bin, pass an otherwise empty private directory and
   first verify the system clang-18, ld.lld-18 and library resolution.
   The extra empty paths then resolve nothing. This system-layout fallback
   has not been run here. The probes check the original LLVM 18 package
   digest. Investigate differences before treating results as comparable.

Neither this replay nor matching totals establish real game behavior.
