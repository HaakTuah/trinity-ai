# Offline request inventory for #20 and #25

29 December 2026 · Two separate revisions · No combination tested

| Driver revision | Setup fetches | Live fetches | Total | Distinct destinations | Declared bytes counted once |
| --- | ---: | ---: | ---: | ---: | ---: |
| [#16](https://github.com/HaakTuah/trinity-ai/tree/b4e52f65143d5ae920364cff91db03074d42e219/tools) | 6 | 9 | 15 | 12 | 11,089,725 |
| [#26](https://github.com/HaakTuah/trinity-ai/tree/fe04a9a4dcea7472159353ccff6d298c3c0b5aed/tools) | 6 | 3 | 9 | 9 | 11,047,085 |

Both counts: The two drivers declare 12 distinct SHA-256 values on #16 and nine on #26. Each matched one destination in [the inventory](sources.txt). S means setup, L means live, SL means one call from each, and a dash means absent. The probe compares full URLs, destinations, lengths, digests and call frequencies by driver. It uses the [archived paths and digests](https://github.com/HaakTuah/trinity-ai/blob/19cf1662a2dddee432d50a5951613917991729ab/evidence/rechecks-2026-12-27/paired/inputs.sha256.txt) with a separate transcription of expected paths, revisions, sizes and callers. No cache or licence audit supplied the expectations.

- **#16** called `fetch_tables()` once inside setup. Retain [v0.2.4’s MP3 pin](https://github.com/HaakTuah/trinity-ai/blob/b4e52f65143d5ae920364cff91db03074d42e219/docs/build.md#which-revision-to-use) `a81185b6`. Both table digests also match #26’s historical `48c65bec`. A digest alone cannot tell these sources apart. The three shared archives are N64Recomp, fmt and toml++. The three runtime files add 42,640 bytes.
- **#26** produced zero fetches from [#25’s original](https://github.com/HaakTuah/trinity-ai/blob/50b93a38272cc5df1c6b741e22181dda5077f184/docs/build.md#reviewing-the-pins) `live.sources` call. Use `live.inputs(prepare=True)`. It rechecks six setup inputs and requests only Rabbitizer, SLJIT and the browser patch on this head. Recount any combined revision.

Challenged 2026-12-29. Both faults changed a disposable #16 copy of `tools/live.py` before import. Both returned 1 with one missing and one extra live call. The first changed only the patch parent directory from `patches` to `other`. The second requested toml++ twice in place of fmt and toml++. All 15 calls and the same 12 distinct input tuples remained. Only their frequencies changed.

## Replay

Inspect [the probe](requests.py.txt) and the trusted pinned drivers first. Use an unprivileged, credential-free Linux sandbox with socket creation denied, Python 3.11 or newer (tested on 3.13.5), Git and all three commits already available. From the clone root put both text files together in private `build/evidence/`. Run each command separately. The first two return 0. Check the last two report the specific missing and extra calls above.

```sh
umask 077
ulimit -c 0
python3 -IBS build/evidence/requests.py.txt 16
python3 -IBS build/evidence/requests.py.txt 26
python3 -IBS build/evidence/requests.py.txt 16 parent
python3 -IBS build/evidence/requests.py.txt 16 repeat
```

Calls were intercepted before cache access. The probe stubs archive reads, runtime file I/O, subprocesses and installation during the dry run. No inputs were downloaded or verified against actual bytes. No compilation, packaging, upstream lookup or gameplay was tested by this probe.
