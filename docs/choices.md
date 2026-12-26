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

## Open choice

This experiment makes no enduring choice of strategy, simulation engine or data store.
Before committing to a stack, compare the candidates on the same visible-state decision,
record access and upkeep costs, and measure complete games on the actual engine.
Follow the trial and independent readings in [the choice procedure](../core/tasks/choices.md).
