# Chilly Waters saved tag

Local evidence at `835485491f45bdd813a9d2cc4f619340061398f8`. Target v0.2.4, source, tests, manifest and pins unchanged.

## What the public source says

The [v0.2.4 reader](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L217-L238) takes seven ID bits. Saved `0xc0` would mean ID 64, outside the 14 guests. The [native lookup](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/src/boards.cpp#L1854-L1860) falls back to zero for an invalid ID. The [initializer](https://github.com/n64hub/mario-party-trinity-recomp/blob/230ef25d54059cd14c2aef6ddd14792053bc2c85/mp3-patches/boards.c#L14584-L14590) writes `0x80` for Chilly.

Both newer [readers](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/mp3-patches/boards.c#L231-L260) use bit 7 for a saved board, bit 6 for Bowser Bomb off, and six low bits for guest ID. Without bit 7 the game can fall back to the selected board. The observer rejects those untagged cases.

- v0.2.11  [setup](https://github.com/n64hub/mario-party-trinity-recomp/blob/1561ecb093df4d144c63056de105a1b78e687f72/src/boards.cpp#L2510-L2523) · [flag](https://github.com/n64hub/mario-party-trinity-recomp/blob/1561ecb093df4d144c63056de105a1b78e687f72/src/boards.cpp#L2576-L2587) · [init](https://github.com/n64hub/mario-party-trinity-recomp/blob/1561ecb093df4d144c63056de105a1b78e687f72/mp3-patches/boards.c#L14970-L14995) · [turn call](https://github.com/n64hub/mario-party-trinity-recomp/blob/1561ecb093df4d144c63056de105a1b78e687f72/mp3-patches/bowser_bomb.c#L1316-L1322) · [write](https://github.com/n64hub/mario-party-trinity-recomp/blob/1561ecb093df4d144c63056de105a1b78e687f72/mp3-patches/boards.c#L5408-L5429)
- v0.2.12  [setup](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/src/boards.cpp#L2501-L2514) · [flag](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/src/boards.cpp#L2567-L2578) · [init](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/mp3-patches/boards.c#L14970-L14995) · [turn call](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/mp3-patches/bowser_bomb.c#L1316-L1322) · [write](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/mp3-patches/boards.c#L5408-L5429)

The [option row](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/mp3-patches/mp1_options.c#L88-L115) is available with MP2 and defaults to on. For a fresh party with it off, byte 17 changes as follows.

| Board | On initialization | At the first regular turn |
| --- | --- | --- |
| Chilly, board 0 | `0x80` | `0xc0` |
| Guest on board 0, ID 1–14 | `0xc0 + ID` | unchanged |
| Other native board 1–5 | clear | `0x40` |

Initialization adds `0x40` only for a resolved guest. Native boards add it at turn event (−5, 7), before rolling. Zero-based slot 4 returns early. This requires unrecorded options (byte 14 bit 7 clear), turn ≤ 1 and Story mask `0x04` clear. With the Bomb on, omit `0x40`. This is source evidence, with no claim about play or loading.

## Offline synthetic comparison

Run `replay.py` manually from the clean checkout root using Python 3 on Linux with libseccomp, Make and GCC. It checks the original source and fixture digests, blocks network calls and tests disposable copies. Both normal and `--sanitize` runs exited 0 with identical summaries. The latter runs address and undefined-behavior checks on the probes. LeakSanitizer could not trace processes here and was excluded. Unchanged `make test` passed 388 C checks and 10 Python tests.

Each build tested 1,048,576 fixed cases across every board and tag byte, CPU and human, four seats and two exits. Only board 0 CPU turns with allowed tags read the selector or emitted a record. Another 7,776 sequences varied `80 c0 81 c1 00 40` (hex) across five callbacks with byte 14 set to `0x80`. A late mismatch can suppress output after a selector read.

| Observer | CPU records at 80 / c0 | Mixed 80 and c0 emitted | Original C checks passed / failed |
| --- | --- | --- | --- |
| Unchanged v0.2.4 | 8 / 0 | 0 of 30 | 388 / 0 |
| Experimental default or v0.2.4 | 8 / 0 | 0 of 30 | 388 / 0 |
| Assumed v0.2.11 or v0.2.12, raw tag compared | 8 / 8 | 0 of 30 | 387 / 1 |
| Assumed v0.2.12, raw tag equality omitted | 8 / 8 | 30 of 30 | 387 / 1 |

The sole expected conflict is the original fixture at line 138 rejecting signed −64 (`0xc0`) among all 255 unsupported bytes. Keep that protection for v0.2.4. Only a proven newer context could justify also admitting exactly `0xc0` and requiring the entry byte unchanged on every callback. The experimental profile is a build assumption. The observed bytes give no version proof. An unsupported older `0xc0` can look identical, even with the options bit set. The [minimum version](https://github.com/n64hub/mario-party-trinity-recomp/blob/8cb42ddc82e192e5a5e5588af248fea5e802c8ac/docs/mods.md#L35-L39) supplies no exact runtime identity. Keep the existing target and gate.

Replay SHA-256 `e7c17ade2970a254c1787901c62cce2557d0faf303929b767ddbcc52d6a9d445`

Summary SHA-256 `395f93168437662490dec38dcb2662560adcbadb257722c82091c8dd69ba6670`
