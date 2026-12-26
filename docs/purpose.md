# What trinity-ai is for

## Who uses it

The intended audience is Mario Party Trinity players who want stronger CPU
opponents under the same rules. Mod developers can test one decision in
isolation without any game data. The [stand-in predicts][prediction] that local
players want CPUs that pick better routes and a fair contest where
they can see how a CPU got ahead. Both predictions remain untested.

## What it does

In a Trinity v0.2.2 party, players take turns moving, choosing paths and spending coins.
They play minigames between turns. Stars decide the winner, with coins breaking a tie.
The mod targets the turn-based board game with rules supplied by Trinity. The first
experiment observes a CPU’s committed exit at a two-way junction on Chilly Waters.

Remembering previous plays is outside the skill being tested at this fork.
A future route policy gets only what a player can see there. It has no extra
memory of previous moves or parties, hidden state, future rolls or indication
of which opponents are human. The observer checks the current actor solely
to exclude human decisions. Trinity teaches the rules and controls the timing.

### Time to the first choice

Time a fresh offline Chilly Waters party from launching Trinity to the first
frame a human can choose between legal board actions with different consequences.
Include startup, setup and earlier play. Menus and forced moves do not count
as choices. Stop before the player responds, even if no CPU has seen a fork.

The [provisional target][prediction] is a candidate median at or below the
stock median. Record the budget in seconds from repeated unmodified runs
before testing a candidate. Match the Trinity build, machine, settings, starts
and input timings. Unmatched runs leave the result open.

Separately, aim for **zero extra prompts, zero added frames and zero added
wait** at each matched choice. At a CPU fork, compare the same approach
from the first visible step into the junction to the first visible step
along the chosen exit. Count prompts and game frames. Use display timestamps
to compare elapsed time and individual frame durations so a held frame counts
even when the game advances the same number of frames. If the endpoints
cannot be matched or timing is too coarse or noisy to distinguish a stall,
leave the wait unverified.

Both targets are unmeasured. Timing is outside the [local observation](hook.md#one-local-check).

## What it is not

The mod supplies no game, ROM or assets. It leaves human play, information access,
dice, economy, minigame ability and rules unchanged. Observation never chooses a path.

## What is not known

Only local play can establish whether the package loads and the event matches the
visible exit exactly once. It remains to be shown that visible information improves
decisions, that the engine can repeat seeded starts and that enough complete parties
can run for a meaningful comparison. Synthetic tests answer none of these questions.

## Milestones

1. [#2](https://github.com/HaakTuah/trinity-ai/issues/2) — See one CPU choice and confirm that a human turn stays silent.
2. [#3](https://github.com/HaakTuah/trinity-ai/issues/3) — [Score both routes](choices.md#proposed-trial) without acting. Only then consider one reversible CPU change.
3. [#4](https://github.com/HaakTuah/trinity-ai/issues/4) — [Time complete games](party-trial.md) before scaling. Match candidate and control by seed and seat against three strongest stock opponents.

[prediction]: https://github.com/HaakTuah/trinity-ai/issues/17#issuecomment-8085575101
