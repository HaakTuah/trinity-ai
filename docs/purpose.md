# What trinity-ai is for

## Who uses it

The intended audience is Mario Party Trinity players who want stronger CPU
opponents under the same rules. Mod developers can test one decision in
isolation without any game data. Our working assumption is that local players
want both a tougher board opponent and a contest they can tell is fair.

## What it does

In a Trinity v0.2.2 party, players take turns moving, choosing paths and spending coins.
They play minigames between turns. Stars decide the winner, with coins breaking a tie.
The mod targets the turn-based board game with rules supplied by Trinity. The first
experiment observes a CPU’s committed exit at a two-way junction on Chilly Waters.

Remembering previous plays is outside the skill being tested at this fork.
A future route policy gets only what a player can see there. It has no extra
memory of previous moves or parties, hidden state, future rolls or indication
of which opponents are human. The observer checks the current actor solely
to exclude human decisions. The target is zero extra prompts or delay before
the first choice. Trinity teaches the rules and controls the timing.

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
2. [#3](https://github.com/HaakTuah/trinity-ai/issues/3) — Score both routes without acting. Only then try one reversible CPU change.
3. [#4](https://github.com/HaakTuah/trinity-ai/issues/4) — Time complete games before scaling. Match candidate and control by seed and seat against three strongest stock opponents.
