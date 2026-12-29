# Which requests the paired runner makes

29 December 2026 · #20 and #25 · Local evidence only

The [original inventory](https://github.com/HaakTuah/trinity-ai/tree/5396e4d57538d910e13d9ddf90a8b86da547db9b/evidence/rechecks-2026-12-29/inventory) reproduced both separate counts. All eight files of that recovery directory, including its checksum list, matched the fetched commit byte for byte. The archived paired v9 experiment with types has a third pattern.

| Driver | Setup fetch calls | Live fetch calls | Distinct files | MP3 |
| --- | ---: | ---: | ---: | --- |
| #16 b4e52f65 | 6 | 9 | 12 | a81185b6 |
| #26 fe04a9a4 | 6 | 3 | 9 | 48c65bec |
| Paired v9 with types on #16 | 6 | 6 | 12 | a81185b6 |

Both counts: The paired drivers declare 12 digests. All 12 rows of the original sources list matched exactly once by full URL, destination, size and digest, totalling 11,089,725 bytes. For this experiment read S and SL in the #16 column as setup only. The six L rows belong to preparation.

- Setup called `fetch_tables()` once and checked both tables and all four compiler archives.
- `live.main()` with `--prepare` checked those six again and requested Rabbitizer, SLJIT, the browser patch and the three runtime files. All 12 passed the real byte checks.
- `live.run()` checked all 12 once more without a fetch before calling the packaging command. The probe stopped there. Later table checks in `tools/verify.py` are outside this count.

Challenged 2026-12-29. Substituting only #26’s historical MP3 revision in memory preserved all cache checks and call counts. Full URL comparison identified two missing table requests and two unexpected ones. Retain the v0.2.4 pin. The source revisions cannot be distinguished by those cached bytes.

## Repeat

Inspect the [paired guide](https://github.com/HaakTuah/trinity-ai/tree/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27) and [probe](stages.py.txt). Verify the archive lists against #1. Follow the guide’s offline precautions including externally denied sockets, no credentials, private home and temporary folders, umask 077 and disabled core dumps. Tested on Linux with Python 3.13.5.

Use a disposable #16 source copy. Apply the [overlay and invalid-progress supplement](https://github.com/HaakTuah/trinity-ai/tree/a38eea97be222634d535d175fea6b0cc95dacc9c/evidence/combined-2026-12-27), then paired-v7, paired-v7-v9 and the type supplement in order at strip level one, zero fuzz and no offsets. Omit the optional moves. Supply only verified copies of the 12 regular files under its build/cache. From that copy run the following under the guard. Give the probe, original inventory sources and paired inputs list as absolute paths.

```sh
python3 -IBS "$PROBE" "$SOURCES" "$PINS"
```

A successful probe requires both the correct requests and the two expected mismatches under substitution. Fetch calls used cached copies. Extraction, compiler invocation and installation were stubbed. No downloads, package builds, external validation or gameplay took place in this probe.
