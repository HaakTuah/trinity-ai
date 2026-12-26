# Core manifest

Core: HaakTuah/agent-core at c8f22cea883045f15257fa8729b26ae45e86a4f2, copied whole under core/ (never edited here).
Paths: in the core's files, one into floor/, roles/, tasks/, tools/, kinds/, scripts/, setup/ or archive/ is under core/; any other is ours.
Floor: whole. Kinds: game.

## Names
- A task: an entry of the queue in `docs/PROGRESS.md`.
- The main lane: that queue, in order.

## Slots
| Slot | Here |
| --- | --- |
| *owner's account* | `HaakTuah` |
| *follows* | `releases` |
| *progress file* | `docs/PROGRESS.md` |
| *report* | the PR's description |
| *settling references* | `docs/purpose.md`, `AGENTS.md` and the entry's own text |
| *descriptions* | the project's README and `AGENTS.md` |
| *copies check* | `core/scripts/copies.mjs` with `checks/copies.json` |
| *size marks* | `checks/sizes.json` |
| *large file* | over 50 KB |
| *one at a time* | the main lane's entries |
| *design-checked PRs* | none yet |
| *review reference* | the entry's own text |
| *planning design* | none yet |
| *hard work* | an entry's hardest problems |
| *major version checks* | `make test` and `make package` |
| *other builders' checks* | `make test` |
| *game page* | `docs/purpose.md` |
| *computer players* | Trinity's CPUs. All decisions still run in the stock game. |
| *measured players* | No trials yet. See the comparison in `docs/purpose.md`. |
| *what they are shown* | Trinity supplies the stock view. The observer supplies no input to a player. |
| *use-against-ignore measurement* | No command yet. The observer makes no choices. |
| *where the numbers go* | No results yet. Future comparisons belong in the trial's PR report. |
| *where rules are taught* | Trinity's existing board prompts and instructions. |
| *mutation tool* | `none` because the core lacks a C tool and a reader for Python's mutmut reports. |

## Tools
The core's default (`core/tasks/roles.md`, "Tools are preferences"), save each role a row orders otherwise.

| Role | Preferred | When it is not at hand |
| --- | --- | --- |

## Pace
None set: no session slows work to save usage (`core/roles/orchestrator.md`, "The pace is the owner's").

## Differences
- ".github/workflows/codeql.yml" adds C and Python to the starter's Actions scan, retaining the same pinned workflow and protections.
