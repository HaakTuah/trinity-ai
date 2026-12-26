# Choices that are hard to undo

Read whole: 2026-12-26

## Constraints for the first experiment

The experiment has to fit one standalone Trinity v0.2.2 mod, observe a single CPU
decision without changing it and run synthetic checks with zero game files. It needs
no service, permanent storage or player account. An actual party still needs a
player's local installation.

[Trinity’s mod guide](https://github.com/n64hub/mario-party-trinity-recomp/blob/v0.2.2/docs/mods.md)
defines the target. The prototype compiles C for MIPS with Clang and LLD and packages
it with RecompModTool. The same observer runs under a native C compiler in tests.
Python handles build preparation and verification outside the game.

## Proposed trial

After [#6](https://github.com/HaakTuah/trinity-ai/issues/6) passes, get an
independent review of the trial brief and queue for
[#3](https://github.com/HaakTuah/trinity-ai/issues/3) before building.

Can a player with one movement count left see a direct choice between
ordinary Blue and Red spaces? Whether such a fork exists on Chilly Waters
is unknown. First check for evidence that the count and both legal landings
are visible together before the decision. The [observer](hook.md) reports a
committed exit. It cannot prove that view. If any evidence is missing,
keep the case synthetic and leave stock play alone.

Freeze invented pairs before scoring. Rank Blue (+1) above Red (−1) for
their [usual coin effects][landing]. These scores express preference only.
The coin amounts can vary, and duels or hidden blocks may change the
outcome. A Star offer would require more evidence about the route, price
and eligibility.

The preference for Blue should follow the space when arrows swap. Changing
concealed facts or a scripted stock exit alone must leave both scores
and the reason unchanged. Keep those facts outside the scorer. Require
abstention for a tie, missing evidence, a human or an unsupported turn.
Compare with the scripted exit only after scoring. Run the fixed set once
and report every case. Any wrong score, reason or fallback fails the trial.
Even a clean run leaves real opportunities and playing strength unproved.

## Tools for this trial

Use a native C function on invented inputs only. It can share the existing
[test setup](build.md) and be removed in one PR without touching the mod,
saves or game. A Python prototype would need a second implementation to
check the same logic on MIPS. A live hook would depend on unverified inputs.

On 2026-12-26 a search of GitHub, vcpkg and ConanCenter for Trinity fork
scoring found no package that checks these visible facts. [igraph][graph]
handles graph paths. Our [licence policy](../core/floor/topics/licences.md)
excludes GPL libraries from the mod under rule 10.
[Unity][unit] supplies C test assertions already covered by the native harness.
Both repositories were unarchived, with releases [1.0.1][graph-release]
and [2.7.0][unit-release] respectively. Neither supplies the decision rule.

## Open choice

This experiment makes no enduring choice of strategy, simulation engine or data store.
Before committing to a stack, compare the candidates on the same visible-state decision,
record access and upkeep costs, and measure complete games on the actual engine.
Follow the trial and independent readings in [the choice procedure](../core/tasks/choices.md).

[landing]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/10C230.c#L2897-L2950
[graph]: https://vcpkg.io/en/package/igraph.html
[unit]: https://conan.io/center/recipes/unity
[graph-release]: https://github.com/igraph/igraph/releases/tag/1.0.1
[unit-release]: https://github.com/ThrowTheSwitch/Unity/releases/tag/v2.7.0
