# Which fork the observer sees

[Trinity v0.2.2][mods] loads a `mariopartytrinity` mod into MP3. The supported
event is a two-arrow junction handled by Chilly Waters' `MB1Ev_BranchMain`.
A forced move, a different handler such as `MB1Ev_Branch4`, or a different
board can look similar on screen and still produce no record.

## Read one record

This example uses invented values from the [native test](../tests/observer.c).

```text
[trinity-ai] Chilly Waters turn=003 P2 CPU arrow=2 from=001/002 next=005/000
```

- `P2` means player array slot 1, displayed one-based. The controller port can differ.
- `arrow=1` means the first exit in the pair (index 0), the default.
  `arrow=2` means the other exit (index 1). Neither has a fixed compass direction.
- `from` and `next` are zero-based chain/space pairs. The latter is the next
  space scheduled by the board. The hook runs before the subsequent walk.

## One local check

Launch [desktop Trinity v0.2.2][launch] from its folder. On Linux, run
`./MarioPartyTrinityRecompiled` in a terminal. On Windows, the [release
build][subsystem] can hide standard output. Try this in Command Prompt
to display just observer lines.

```bat
MarioPartyTrinityRecompiled.exe | findstr /L /C:"[trinity-ai]"
```

Before starting a party, open
**Mods > Install Mods**, select `build/trinity_ai.nrm` and enable **Trinity AI Observer**.
Leave other mods disabled for this check. Start a fresh offline Chilly Waters party
with a CPU and a human. Compare their turns at **one two-arrow fork**, in
either order. Both must approach from the same space and see the same two exits.

- **Human turn.** Keep the stick centered initially and wait before confirming.
  The arrow pulsing by default is arrow 1. The other is arrow 2. Then play
  normally and check that the human turn produces no observer line.
- **CPU turn.** Note the turn and seat. Watch which arrow remains as the other
  shrinks and which exit the CPU takes. Use the human turn to number the exits,
  even if the first pulse you notice on the CPU turn is on arrow 2.

Output may be buffered until the game exits cleanly. Console routing is untested.

- **Pass** if exactly one CPU line matches the turn, seat, surviving arrow and
  movement, the human turn stays silent and play continues normally.
- **Fail** on a clear mismatch, duplicate, human record or disrupted play.
- **Inconclusive** if no failure is evident but the CPU line is missing, the
  approaches or exits differ, or you cannot verify the default pulse, turn,
  seat, surviving arrow or movement.

A failure or inconclusive check leaves [#6](https://github.com/HaakTuah/trinity-ai/issues/6)
open. After any result, return to the launcher, open **Mods** and disable the
observer before another party. Keep game files and saves local. Record only
the outcome and whether the CPU line matched and the human turn stayed silent.
Do not save or share full logs.

## Evidence for the four hooks

Trinity pins [MP3][mp3] at `48c65bec`. Its [function symbols][symbols] give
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

[launch]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/README.md#L23-L27
[subsystem]: https://github.com/n64hub/mario-party-3-recomp/blob/48c65bec0db46eff507587474e1918a7e0d1d8c6/CMakeLists.txt#L407-L415
[mods]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/docs/mods.md
[mp3]: https://github.com/n64hub/mario-party-3-recomp/tree/48c65bec0db46eff507587474e1918a7e0d1d8c6/lib
[symbols]: https://github.com/n64hub/mario-party-3-recomp/blob/48c65bec0db46eff507587474e1918a7e0d1d8c6/syms/marioparty3.us.syms.toml
[data]: https://github.com/n64hub/mario-party-3-recomp/blob/48c65bec0db46eff507587474e1918a7e0d1d8c6/syms/marioparty3.us.datasyms.toml
[tag]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/mp3-patches/boards.c#L217-L233
[guest]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/mp3-patches/boards.c#L2089-L2102
[save]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/mp3-patches/boards.c#L14528-L14532
[bowser]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/mp3-patches/bowser_bomb.c#L250-L251
[tree]: https://github.com/n64hub/mario-party-trinity-recomp/blob/7e47bd0d915acc90b2aaf8aac80fb020ddc97271/mp3-patches/bowser_bomb.c#L905-L923
[layout]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/include/game/gamework_data.h#L38-L137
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
