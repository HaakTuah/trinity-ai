# Reproducing the offline runner checks

27 December 2026 · Chilly Waters · Observation only

These are separate experiments on disposable copies. V5 to v9 identify **runner drafts**. No change here installs a mod or updates a pull request. No party, decision quality, engine throughput or live activation was measured. [The desktop observation](https://github.com/HaakTuah/trinity-ai/issues/6) remains separate on v0.2.4.

## Where to start

| Question | What to read | Measured locally |
| --- | --- | --- |
| Did a test body actually run? | [Independent witnesses](reader/RESULT.md) | V9 rejected the demonstrated false successes. It can also reject a valid method stored in a slot. |
| Can all assertions pass and the command still fail? | [Standalone receipt](standalone/receipt-26.md) | Yes. A child exit of 23 after the last marker failed the driver despite 450 passes. |
| Did the local project checks agree? | [Runner comparison](shape/RUNNER.md) | The original passed all 11. V9 failed types alone. A separate two-file correction passed all 11. |
| Does the experiment still run the automatic comparison? | [Paired v9](paired/v9-RESULT.md) and [correction](paired/v9-RESULT-types.md) | 487 passed, including 36 direct and 36 automatic trials. |
| What does a green architecture check establish? | [Parser comparison](shape/README.md) | A forbidden import failed only when the Python reader was present. |
| Does the current observer recognize both latest tags? | [Board evidence](board/receipt.md) | It accepts the older tag and rejects the additional tag. The data alone cannot identify the host version. |

## Preserve the inputs

1. In this directory verify `sha256sum -c SHA256SUMS`. The list covers every other file here. Keep inert originals. Inspect the diffs, commands, paths, tool versions and any cached inputs before making working copies. Preserve LF and whitespace. For probes, remove only the final `.txt` in working copies, with the paired prefixes explained below. The standalone wrapper recipe in `shape/RUNNER.md` instead reads the inert patch names directly.
2. Use separate trusted x86-64 Linux checkouts. Run as an unprivileged user with no credentials or game files, external network denial, private home and temporary directories, `umask 077`, core dumps disabled, bounded child supervision and Python assertions enabled. Use verified pre-existing inputs. No automatic installation. For the local project wrapper use the recorded Node v24.22.3 and locked modules. A local result gives no hosted review or integration evidence.
3. Keep command status, known suite counts and missing evidence separate. A successful probe may prove that an intentionally broken command failed. An interruption and later damage can leave the same valid prefix. Neither permits a successful command. Missing or empty progress after launch gives unknown counts. The earlier interrupted commands still have no verified exits.

## Standalone #26 at [fe04a9a4](https://github.com/HaakTuah/trinity-ai/tree/fe04a9a4dcea7472159353ccff6d298c3c0b5aed)

Use the [standalone recipe](standalone/replay-26.md) with CPython 3.11 or later. The two verified interpreters were `python3` (3.12.14) and `/usr/bin/python3` (3.13.5). The [included v5 patch](standalone/proposal-26-fe04a9a4-v5.patch.txt) matches the [preceding archive](https://github.com/HaakTuah/trinity-ai/blob/a38eea97be222634d535d175fea6b0cc95dacc9c/evidence/combined-2026-12-27/proposal-26-fe04a9a4-v5.patch.txt).

- Put that v5 patch and the standalone inputs in the checkout’s ignored `build/`. Drop the final `.txt` on the patch, scripts and `receipt-26.sha256.txt`. Keep both Markdown names unchanged. Run `sha256sum -c build/receipt-26.sha256` from the checkout root. The **22** listed inputs include v5. The historical v8 diagnostic `prove_focused.py` and the type supplement are outside that list. The current recipe uses `prove_final.py`.
- An independent replay recovered all 22 digests and reproduced identical source trees from the full patches and matching v5 deltas. Two fresh standalone LLVM 18 builds of v9 used nine verified inputs and passed 388 C assertions, 26 Python methods and 36 direct trials with 16 synthetic records. In the standalone receipt a “pair” means opening and closing markers for one direct trial.
- Reproduce v9 unmodified first. Apply [the type supplement](standalone/proposal-26-v9-types.patch.txt) separately at strip level one with zero fuzz to a fresh v9 copy. It supplies a real traceback and scopes an instance override. Both interpreters passed 414 native checks, 20 replay cases, nine command cases and 23 method checks on this copy. These comparisons overlap. Do not add them together.
- Restore the five original [reader scripts](reader/) named in `reader/RESULT.md` in a separate directory. Run `python3 -IBS SCRIPT TREE` from the outer checkout. Check both slot outcomes and inspect the prefix and selection output. Follow [the group-interrupt comparison](reader/INTERRUPT.md) separately. A signal to both processes can hide child status 23 while the driver preserves counts and terminates by signal. This comparison uses a synthetic child in its own process group. Custom runners that bypass the result callbacks are outside this evidence.

## Paired #16 at [b4e52f65](https://github.com/HaakTuah/trinity-ai/tree/b4e52f65143d5ae920364cff91db03074d42e219)

Start with [the paired guide](paired/README.md). Use only the [earlier overlay and invalid-progress supplement](https://github.com/HaakTuah/trinity-ai/tree/a38eea97be222634d535d175fea6b0cc95dacc9c/evidence/combined-2026-12-27) in that order. The first run passed 482 checks and exposed reporting defects. Keep its prepared `build/trial` untouched. Use fresh copies for each later stage. The alternative [portable setup](paired/PORTABLE.md) is inferred. The measured path checked the local compiler files and cache.

**Paired v7.** Follow [the v7 receipt](paired/v7-RESULT.md). Apply `paired-v7.patch` to a prepared copy at `build/paired`. Put the four `v7-*.py.txt` probes together in `build/v7-replay/`, removing both `v7-` and `.txt`. From the outer root run each as in the guide, using the new script path. Give `clean.py`, `interrupt.py` and `edges.py` the absolute LLVM directory. Give `methods.py` no argument.

The unprefixed `port.py` can instead reconstruct the fixture differences using separate standalone v5 and v7 patches as comparison inputs. It needs an absent `build/paired`. The 485 clean checks did not catch a suppressed generator behind an adapter.

**Paired v9.** In a fresh outer checkout follow [the v9 receipt](paired/v9-RESULT.md). Copy only the `v9-*.py.txt` probes into its `build/` after preparation, removing both `v9-` and `.txt`. The corresponding receipts and inner lists use their original names without `v9-` or `.txt`. Keep them separate from the earlier receipts.

Give this version of `port.py` the paired v7 supplement, standalone v7 and standalone v9 as described. Both port scripts require the #26 revision locally. Alternatively put prepared paired v7 at `build/trial`, copy to `build/paired` and apply `paired-v7-v9.patch` only to the latter. Use the [typed variant](paired/v9-RESULT-types.md) separately. Its `RESULT.md` means the v9 receipt. Both clean v9 runs passed 388 C, 27 Python and 72 packaged checks with 32 synthetic records.

[The mixed failure check](paired/v9-RESULT-acceptance.md) used one extra Python test. A missing or same-size damaged runtime input prevented all 72 trials. One skipped method and a fault in the first nonempty automatic comparison gave 452 passed, one failed and 35 unrun. Repairing the child still left the command failing until the skipped method ran. The extra assertion explains the final 488 passes. An independent five-patch replay reproduced 28 identical files, 415 native passes and all 32 nonbinary entries of the three v9 inventories. Both unprepared and missing-cache runs returned 1 with 72 unrun.

Neither port stacks a standalone full patch on the paired tree. Leave the optional moves out. The v7 and v9 internal checksum lists include generated outputs and external inputs with their original local names. Use the top-level checksum list to check the archive itself.

## Mapping the paired files

The two proposal-map diffs in [shape](shape/) are alternatives against [#27’s original map](https://github.com/HaakTuah/trinity-ai/blob/a59daee8e89da5f19fd2a677d9c547ec15c02a99/checks/shape.json). They will not apply to #16’s map alone. Keep the six proof paths. Only the header variant assigns `tests/automatic.hpp` to the Linux harness. Neither gives the reader C++ dependency analysis. Use [the comparison](shape/PAIRED.md) to distinguish assignment from enforcement. [Selection](shape/SELECTION.md) used six individual paths on each map. The three native inputs selected the entire suite. The Python inputs included all six mandatory tests. The job predicates were checked locally.

## Board version

Run [the board probe](board/replay.py.txt) in a fresh checkout of [83548549](https://github.com/HaakTuah/trinity-ai/tree/835485491f45bdd813a9d2cc4f619340061398f8) with a private `build/`. Repeat with `--sanitize` under the [documented conditions](board/receipt.md). Trinity v0.2.11 and v0.2.12 can set byte 17 to `0xC0` with Bowser Bomb off. All 30 mixed-tag sequences showed why checking the entry byte matters. Retain v0.2.4’s deliberate rejection until version selection is proven.

---
_Generated by [Codex](https://openai.com/codex/)_
