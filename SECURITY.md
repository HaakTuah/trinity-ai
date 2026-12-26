# Security

The floor's rules hold here whole: `core/floor/security.md` and `core/floor/topics/`. This file adds, under the
floor's numbers, what only this project has and what the floor leaves to it; who might attack it is
`docs/threat-model.md`, with the floor's.

## What this project adds

3. **The protected files,** besides those the floor names:
   - **the trusted builder:** as the floor has it.
   - **the rule files:** `docs/threat-model.md`;
   - **the checks on the work:** the configs of the core's copies, shape, reading-size and licence checks
     (`checks/copies.json`, `checks/copies-baseline.json`, `checks/shape.json`, `checks/shape-baseline.json`,
     `checks/sizes.json` and `checks/licences.json`) and the licence audit (`checks/licences-audit.json`).
5. **Untrusted input, and its checks:**
   - Game state. `src/observer.c` checks the board and current CPU before following
     the turn through the hooks. It drops missing, duplicate or inconsistent events.
     limits: Trinity [MP3 ABI](docs/hook.md#evidence-for-the-four-hooks),
     board 0 with tag 0x80, seats 0–3, turn 1 through the final turn (at most
     127), chain and space bytes 0–127,
     exactly 2 arrows and one 32-bit choice of 0 or 1
     per branch call. Overlap suppresses output until all calls return.
     At depth 255 observation stops until reload. No polling or retries.
     hostile tests: `tests/observer.c`, `tests/live.cpp`.
   - Build and test downloads and cached files. `tools/setup.py` verifies exact lengths and
     SHA-256 digests before parsing or compiling. The test driver `tools/live.py`
     uses the same checks. Both extract regular files into temporary directories.
     limits: 4 source archives and 2 symbol tables for packaging, plus 2 archives
     and 1 patch for the JIT, 2 runtime source files and their licence.
     Each download takes at most 120 seconds and 4150580 bytes. hostile tests: `tests/test_setup.py`.
   - Trial arguments and manual markers. `tools/party_trial.py` validates IDs before
     writing the schedule. Timing requires a terminal. limits: 1–32 distinct
     unsigned 32-bit decimal seed IDs, or 1 engine revision of 40 lowercase hex
     digits, 1 unsigned 32-bit settings ID and 1–32 attempts. The timer accepts
     only `go` then one `done` or `fail` per attempt, each on its own line.
     No timeout on human input. An incomplete pilot reports no rate.
     hostile tests: `tests/test_party_trial.py`.
7. **What ships, and its policy:**
   The local build produces one observer package for [desktop Trinity](docs/build.md#which-revision-to-use).
   It reads board state and writes a fixed record to the game's debug output. It requests
   no extra privileges, filesystem access or network access. The build pins external
   inputs in `tools/setup.py`. The project commit fixes the observer and scripts.
   The native test executes the newly built hooks and selected runtime routines
   against synthetic guest functions and memory. Locally, run it
   only in a trusted, private checkout. CI runs it on an ephemeral Linux runner
   without persisted credentials. Its extra pins are in `tools/live.py`.
10. **Licences:** the core's licence check with this project's config (`checks/licences.json`), and its audit of
    what no lockfile holds (`checks/licences-audit.json`).
    Nothing ships yet. The upstream tools and symbol tables stay outside the mod.
