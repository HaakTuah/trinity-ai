# trinity-ai

An observation-only mod for **Mario Party Trinity v0.2.4**. It reports which exit
a CPU takes at a two-way junction on Chilly Waters. Trinity still makes every choice.

**Unreleased. Live verification is pending.** Synthetic checks can test the observer and its
package. They cannot establish that the hook fires in a party or that a CPU plays better.

## Build without game files

The [build guide](docs/build.md#which-revision-to-use) compares the v0.2.2
minimum with v0.2.3 and v0.2.4. All three releases use the same MP3 symbol tables.

```sh
make test
make setup
make package
```

The result is `build/trinity_ai.nrm`. The tests use invented events. Setup downloads
build tools and symbol tables. No ROM, game asset or save belongs in this repository.

CI [checks the packaged hooks](docs/live.md) on synthetic game memory.
The guide lists the extra verified downloads for this optional local test.

## One local check

Use the [record key](docs/hook.md#read-one-record) and
[desktop check](docs/hook.md#one-local-check) to compare a CPU move with a
human taking the same fork. Identify the exits by the human's default pulse.
Keep game files and saves local. Do not save or share full logs.

The [project plan](docs/purpose.md) explains how to compare a later proposal against
the original choice before allowing it to affect play. The [trial guide](docs/party-trial.md)
includes an offline schedule generator and a stopwatch for manually timing whole
parties. Neither tool plays the game or measures CPU strength.
