# Which fork the observer sees

[Trinity v0.2.4][mods] loads a `mariopartytrinity` mod into MP3. The supported
event is a two-arrow junction handled by Chilly Waters' `MB1Ev_BranchMain`.
A forced move, a different handler such as `MB1Ev_Branch4`, or a different
board can look similar on screen and still produce no record.

## Read one record

This example uses invented values from the [native test](../tests/observer.c).

```text
[trinity-ai] Chilly Waters turn=003 P2 CPU arrow=2 from=001/002 next=005/000
```

- `P2` means player array slot 1, the second regular player in [turn order][order].
  Count from P1 regardless of controller port.
- `arrow=1` means the first exit in the pair (index 0), the default.
  `arrow=2` means the other exit (index 1). Neither has a fixed compass direction.
- `from` and `next` are zero-based chain/space pairs. The latter is the next
  space scheduled by the board. The hook runs before the subsequent walk.

## One local check

Launch [desktop Trinity v0.2.4][launch] from its folder. On Linux, run
`./MarioPartyTrinityRecompiled` in a terminal. On Windows, the [release
build][subsystem] can hide standard output. Try this in Command Prompt
to display the startup message and observer lines.

```bat
MarioPartyTrinityRecompiled.exe | findstr /L /C:"SDL Video Driver:" /C:"[trinity-ai]"
```

The [SDL startup line][startup] only confirms that standard output reached
the filter. Count only lines starting with `[trinity-ai]` as observer records.
The pipe may buffer output until [clean exit][flush]. Windows routing remains
unverified.

Before starting a party, open
**Mods > Install Mods**, select `build/trinity_ai.nrm` and enable **Trinity AI Observer**.
Leave other mods disabled. Start one fresh offline Chilly Waters party with
a fixed turn count.

1. Watch a CPU and a human take the same two-arrow fork in either order.
   Compare normal forward walks with the same incoming space and exits.
   [Reverse walks][reverse] can use different tables.
2. On the human turn, keep the stick centered and wait for the default
   arrow to pulse before choosing. That exit is **1**. The other is **2**.
   This turn must produce no record. The [CPU queues a pause][selector],
   so its default arrow may pulse only briefly before it switches.
   Use the human turn to identify arrow 1.
3. On the CPU turn, note the turn number and the CPU's turn-order slot.
   Watch which arrow survives as the other shrinks and where the CPU walks.

After any result, return to the launcher and disable the observer under
**Mods** before the next party. Exit cleanly before judging missing output.

- **Match** requires exactly one CPU line matching the turn, seat, surviving
  arrow and movement, human silence and normal play.
- **Mismatch** includes a wrong or duplicate line, a human record or disrupted play.
- **Inconclusive** applies if no failure is evident but CPU output is missing,
  approaches or exits differ, or the default pulse, turn, seat, surviving
  arrow or movement is unclear.

Only a match clears [#6](https://github.com/HaakTuah/trinity-ai/issues/6).
Report only the result. Keep game files and saves local. Do not save or
share full logs.

## Evidence for the four hooks

Trinity pins [MP3][mp3] at `a81185b6`. Its [function symbols][symbols] give
these overlay and address pairs. Other overlays including `name_81` and
`duel01` reuse the same addresses. The full symbol names select the sections.

| Callback | Section start (ROM) | Target (VRAM) | Check |
| --- | --- | --- | --- |
| Entry | `.ChillyWaters` 0x31B510 | `MB1Ev_BranchMain` 0x80116484 | Begin a CPU fork |
| Return | `.shared_board` 0x0EA790 | `func_800D6D2C_shared_board` 0x800D6D2C | Count each added arrow |
| Return | `.shared_board` 0x0EA790 | `func_800D7518_shared_board` 0x800D7518 | Read selection 0 or 1 |
| Return | `.ChillyWaters` 0x31B510 | `MB1Ev_BranchMain` 0x80116484 | Read the scheduled exit once |

1. **Identify the actor.** Trinity [uses board zero for guest boards][tag]
   and [calls this same fork handler][guest]. Require both board zero and
   [the saved marker][save] in `boardData.bytes[17]` equal to 0x80. Untagged
   saves are excluded. [MP3 resolves player −1][cpu] to the current seat and
   tests bit 0 of its status. Only seats 0–3 qualify. [Bowser][bowser] can
   temporarily use slot 4 and [a different decision rule][tree].
2. **Identify the choice.** The [board handler][branch] uses the incoming space
   to choose a row of exits. [Window construction][build] calls the
   [append routine][add] with flags zero for each nonnegative space ID, leaving
   the initial selection at index 0. Require exactly two completed appends.
   [Human input][human] leaves that index alone while the stick is centered.
   [CPU setup][selector] queues a no-op before the board queues any advances
   and confirmation. The [window loop][highlight] processes each command
   before pulsing the selected arrow. A viewer can miss the initial pulse.
   The [selector][selector] waits for the window process to finish and returns
   its final signed 32-bit index. The observer reads it via the [runtime export][result].
3. **Verify the effect.** The board uses the first link for zero and the second
   for a nonzero answer. [The setter][setter] updates `nlink` and `nidx` for
   nonnegative arguments. At the outer void return the observer reads both
   fields, rejecting negative values and self-loops. It never treats the outer
   return register or a tree prediction as the choice.

The [data symbols][data] give `GwSystem` at 0x800CD058 and `GwPlayer` at
0x800D1108. [The pinned layout][layout] gives the byte offsets and 0x38 player
stride. The observer indexes only the current seat after bounds checks. Each
step rechecks the board, CPU flag, turn, total turns, seat and source. Unexpected
callbacks clear the pending observation. Each entry counts until its return,
including unsupported turns. Overlapping calls produce no record. A later
standalone fork can report once all calls return. If 255 calls are outstanding
the observer stays silent until reloaded. No overlay pointer survives a callback.

## What remains unproved

The hooks assume stock, serial fork processing. An unrelated mod could change
the same state or interleave calls. Synthetic tests exercise the actual hook
bodies with invented byte arrays and return values. The [LiveRecomp test](live.md)
also runs the packaged hooks on synthetic memory. These checks cannot establish
the contents of the board tables, prove that the runtime dispatches these
hooks, or confirm movement. A live party must establish those results.

The mod calls no input, random, movement or game formatting routine. It writes
only its own state and sends one fixed ASCII line via [the runtime's stdout
implementation][print]. [The loader restores registers][restore] after each hook.
No timing, online compatibility or deterministic replay claim follows.

[launch]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/README.md#L25-L29
[subsystem]: https://github.com/n64hub/mario-party-3-recomp/blob/a81185b6300418ba51a88c64770a8241353b7379/CMakeLists.txt#L409-L418
[startup]: https://github.com/n64hub/mario-party-3-recomp/blob/a81185b6300418ba51a88c64770a8241353b7379/src/main/main.cpp#L81-L100
[flush]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/runtime-patches/launcher.patch#L92-L101
[mods]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/docs/mods.md
[mp3]: https://github.com/n64hub/mario-party-3-recomp/tree/a81185b6300418ba51a88c64770a8241353b7379/lib
[symbols]: https://github.com/n64hub/mario-party-3-recomp/blob/a81185b6300418ba51a88c64770a8241353b7379/syms/marioparty3.us.syms.toml
[data]: https://github.com/n64hub/mario-party-3-recomp/blob/a81185b6300418ba51a88c64770a8241353b7379/syms/marioparty3.us.datasyms.toml
[tag]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L217-L233
[guest]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L2089-L2102
[save]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L14584-L14588
[bowser]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/bowser_bomb.c#L250-L251
[tree]: https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/bowser_bomb.c#L905-L923
[layout]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/include/game/gamework_data.h#L38-L137
[order]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/10C230.c#L793-L812
[reverse]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_48_ChillyWaters/31B9F0.c#L1272-L1297
[branch]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_48_ChillyWaters/31B9F0.c#L4835-L4905
[cpu]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/105D50.c#L116-L137
[setter]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/1006F0.c#L393-L402
[add]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/EA790.c#L27-L91
[build]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/EAB00.c#L229-L247
[highlight]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/EAB00.c#L30-L137
[human]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/EAB00.c#L149-L180
[selector]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/EAB00.c#L187-L217
[result]: https://github.com/N64Recomp/N64ModernRuntime/blob/cdf5abbd5026fef5c364c676e4667c45e42b6863/librecomp/src/mod_hooks.cpp#L96-L98
[restore]: https://github.com/N64Recomp/N64ModernRuntime/blob/cdf5abbd5026fef5c364c676e4667c45e42b6863/librecomp/src/mod_hooks.cpp#L28-L56
[print]: https://github.com/N64Recomp/N64ModernRuntime/blob/cdf5abbd5026fef5c364c676e4667c45e42b6863/librecomp/src/print.cpp#L32-L46
