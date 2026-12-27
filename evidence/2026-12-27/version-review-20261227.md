# Trinity versions and one CPU junction

27 December 2026 · Codex · Historical comparison through v0.2.8

**v0.2.4 remains the target of the [separate #6 desktop check](README.md#what-remains-open).**
The manifest minimum of 0.2.2 concerns loading. It gives no evidence of
a correct turn. The comparisons below use source identities and isolated
synthetic fixtures. No pins changed and no desktop release was played.

## Source identities

| Release | Trinity | MP3 |
| --- | --- | --- |
| v0.2.4 | `230ef25d54059cd14c2aef6ddd14792053bc2c85` | `a81185b6300418ba51a88c64770a8241353b7379` |
| v0.2.7 | `0763a2f1dea7b59c10fc4277b01a17d5363be25b` | `6ef439ef1b0a33647f606f676a9bed3b8d4f74ad` |
| v0.2.8 | `d6085ce35c26214f1a9ddcf1bb12805ca88d94c0` | `c7ecce1d214eaacdfd9de5679a1dfd3593813daa` |

| Release | Engine | N64Recomp-browser |
| --- | --- | --- |
| v0.2.4 | `5db4098d9d7a5f22ce5c5703620d03d6567ca03f` | `6070a3b68948a3f97ad633fc0e9c5c08225ba064` |
| v0.2.7 | `a10b6a3f57ffc3939df5b5ac43771335662df20c` | `e04845439bb6d51e8fb9c0103fe9bea4ac439839` |
| v0.2.8 | `26765870b27dff22389fccf15973c48ed916c7bb` | `b14a41825548fee648221ee19fa21e3664741878` |

The three releases shared N64ModernRuntime
`cdf5abbd5026fef5c364c676e4667c45e42b6863` and N64Recomp
`81213c1831fab2521a6a5459c67b63437d67e253`. The function and data
tables kept the same blob IDs, respectively
`2e4ba84b2eacedae9f5c0cdb7f7b62c0dd5137a9` and
`900164a8fdf9e0d5fe9a70bb979caa6f07e93ce8`.

## Recovering a build comparison

Count requests to the fetch helper including cache hits. These counts
depend on the [project revision](README.md#which-revision-to-use).

| Revision | Setup | Test preparation | Distinct files |
| --- | ---: | ---: | ---: |
| #16 merge base | 6 | 6 | 9 |
| #16 | 6 | 9 | 12 |
| #25 | 6 | 6 | 9 |
| #26 | 6 | 3 | 9 |

Only #16 in this table adds three runtime files. It also requests three
shared archives twice. Its 12 unique inputs totaled 11,089,725 bytes.
The [#26 driver](runner/README.md) checks the six setup inputs before
requesting three more in `live.inputs(prepare=True)`. The older #25 and
#26 heads still use MP3 `48c65bec`.

Compare each full path, parent revision, size, digest and multiplicity in
`tools/setup.py` and `tools/live.py`. For each newer release the expected
origins of both MP3 tables and the browser compiler patch changed. Cached
bytes still matched. The newer request lists were projections. Archive
labels cannot authenticate a fresh download. The packager uses unpatched
N64Recomp. The compiler patch affects only the packaged test.
The earlier comparison matched 52 hunks across 14 files to the test
compiler fork. This origin check does not establish distribution rights.

Two clean #16 exports reproduced each package from six setup inputs
(10,425,140 bytes). A missing function table caused a build failure
that left an old package on disk. Check command success and a fresh
digest together.

| LLVM | Bytes | SHA-256 |
| --- | ---: | --- |
| 18 | 3,704 | `0ee52b2647a71aa2b50bed45a1af0fa0274f76a0a1d44c429db2999c6d68cd10` |
| 19 | 3,676 | `cb0bece29ade9fc3a0c86fe1fc38569736c80eff95b4e3e26a40f01c9ff0eade` |

## What changed at the desktop boundary

**v0.2.7.** Both manifests passed the isolated installer ID check for
`mariopartytrinity`. Four mismatches per manifest were rejected before
copying. Applying browser and then Trinity patches preserved the 29
loader and four activation excerpts used by the earlier tests. With
a parsed 0.2.7 version, synthetic registrations and an empty precompiled
registry, the LLVM 19 fixture used 2,672 bytes and four callbacks,
producing one 77-byte CPU record. Disabled, it used zero mod memory
and emitted nothing. Neither fixture exercised the installer UI.

**v0.2.8.** Those 33 excerpts still matched after remapping three ranges.
New code handled overlay restoration and outgoing slot writes. A synthetic
overlay test replaced functions at three identical addresses, then restored
the saved map and bindings. Enabled and disabled runs produced one and
zero records respectively. In four processes, eight serialized exchanges
preserved both 16 MiB regions and a separate 4 KiB observer page. Only the
outgoing flag was set. Two host CPU turns each emitted one record. Ten
host human and four guest CPU turns stayed silent. These observations
exclude the actual scheduler and linked production registry.

A board number alone admits guest games. Check the tag, current seat
and CPU status as well. Party Mode still uses the same three targets
and four phases. Story setup shares some fields. The tag at a Story fork
is unknown, and this record cannot establish the mode.

## Repeated records

The [native restore probe](observer/README.md#independent-controls-on-the-original-head)
models a pending event and invented inputs. A stray second return added
nothing. Restoring the pending choice and repeating the return produced
two identical records in total, as did two complete identical forks.
Changing the actor or clearing CPU status suppressed the second line.
The probe establishes no reachable capture point in Trinity. A restore
can leave prior output visible, so equal lines alone cannot identify
a replay. For a future v0.2.8 comparison start fresh with rewind off,
no override and no restores. Discard ambiguous trials without deduplicating
records.

## Before relying on another target

Recheck the selected release and effective patch order. Verify fresh
package contents, four bindings, debug reference, selector import and
both absolute data addresses against the tables. Check the generated
instructions for those addresses. The two original packages retained
them even though neither table was among the three archive members.
Repeat direct and paired checks at both loads for affected builds.
Revisit installer acceptance, disabled behavior and any changed swap or restore path.
Only the desktop comparison can link the reported choice to visible
movement.
