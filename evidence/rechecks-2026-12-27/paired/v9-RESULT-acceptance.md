# Paired v9 with type supplement, #18 acceptance checks

Prepared by Codex on 2026-12-27 UTC. Offline scratch copy of the typed
tree in RESULT-types.md. Each run used python3 -B -m tools.live
--with-native. Counts are passed/failed/unrun. All five runs passed
388 C checks with none failed or unrun.

| Condition | Python | Packaged | Overall | CLI exit |
| --- | --- | --- | --- | --- |
| Missing runtime input | 27/0/0 | 0/0/72 | 415/0/72 | 1 |
| Same size, one bit changed | 27/0/0 | 0/0/72 | 415/0/72 | 1 |
| Extra skip and paired assertion fault | 27/0/1 | 37/1/34 | 452/1/35 | 1 |
| Repaired child, skip remains | 27/0/1 | 72/0/0 | 487/0/1 | 1 |
| Extra assertion runs, child clean | 28/0/0 | 72/0/0 | 488/0/0 | 0 |

Both cache cases named runtime-print.cpp as invalid before packaging.
The input was restored before launching any child. Each of the last
three cases compiled a fresh child and verified the package digest.
A scratch edit flipped one byte of the first nonempty automatic
comparison just before the existing assertion. The real child aborted
with SIGABRT after 36 direct and one automatic pass. The driver kept
the child failure and printed the Python skip reason once. No child
records were forwarded on failure. Both repaired child runs emitted
32 synthetic records. The skip alone still prevented exit zero.

The extra method checks that the driver selects 72 packaged trials.
It was skipped in two cases and enabled in the last. This explains
488 selected checks instead of the unchanged typed trial's 487.
No production source or shared inputs changed.

For replay use the isolation and exact variant in RESULT-types.md.
Place acceptance.py alongside clean.py in the outer build/ directory.
From build/types run python3 -IBS ../acceptance.py with the same
absolute LLVM directory argument used for clean.py. The probe checks
the typed results module hash, copies the prepared tree to a temporary
directory and removes that copy on exit.
