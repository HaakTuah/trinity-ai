# Planning a Chilly Waters comparison

[Milestone #4](https://github.com/HaakTuah/trinity-ai/issues/4) remains pending.
No candidate, reproducible starts, verified maximum difficulty or engine rate
has been demonstrated here. The tool prints plans and times manual markers.
It cannot launch, control, inspect or authenticate a game.

## Time a stock pilot locally

How many complete parties fit in one wall hour with this setup? Before starting,
give a private setup sheet a numeric ID. Record the exact Trinity build and
source revision, platform class, enabled mods, party length, rules, bonuses,
four characters by seat, CPU settings, reset method, speed and rendering settings.
Use stock play throughout. Fix an attempt count and stall timeout in advance.
Keep the sheet, timing, starts, results, logs, saves and game files offline,
outside the repository. Never supply them to cloud tools.

In a local terminal use `python3 tools/party_trial.py pilot ENGINE_COMMIT SETTINGS_ID ATTEMPTS`.
Supply the engine's 40 lowercase hexadecimal revision, the sheet ID and 1–32
attempts. IDs here and below are decimal integers from 0 to 4294967295 with
no leading zeros. The batch limit bounds a manual session and implies no study size.

1. Type `go` and press Enter just before the first reset or launch. Start the
   game yourself. Keep the clock running across setup, play, recovery and resets.
2. At the official final result type `done` and press Enter. For a crash, hang
   at the timeout, wrong settings or abandoned party use `fail`. Record each
   reason on the sheet. A failed attempt consumes its slot.
3. The final marker stops the timer. Keep the printed summary with the sheet.
   Check counts against observed results and elapsed time against an independent
   wall clock. An interruption, missed marker, system sleep or configuration
   drift invalidates the session. Preserve incomplete counts separately.

Throughput = complete parties × 3,600,000,000,000 / total elapsed monotonic
nanoseconds. It includes operator delay and failed attempts. Report counts,
failures and wall time alongside the rate. Zero completions give no usable
budget. Fast-forward is a setting. A stock pilot cannot establish candidate
cost, automated throughput, skill or a sample size.

## Establish that a pair is possible

- Verify the highest playable stock setting on this build and save profile
  for **all four** CPUs. [MP3 names level 3 Very Hard][level] and
  [Trinity handles 3][patch], but [the selection cap depends on flag 0x2D][cap].
  Confirm the selected level persists into play. Never patch an unlock or
  substitute a lower level silently.
- From each proposed initial condition, independently repeat stock versus
  stock with identical inputs at identical frames. Record actual starting order
  separately from controller seat. Compare frame timing, visible state, rolls,
  decisions and final standings across replays. [MP3 consumes randomness after
  a vertical sleep][frame], so a seed label alone cannot ensure a match.
  Require reproducible starts and stock replays. Check both trial arms agree
  through the first permitted intervention. Later divergence is expected.
  Never force rolls, alter the random stream or pass a seed to a policy.
- Verify one reversible CPU change at the target fork. Preserve the
  [fair-play limits](purpose.md), including human turns, information, economy,
  dice, rules and minigame ability. Keep instrumentation identical and check
  that disabling the change restores stock behaviour.

## Freeze the comparison before play

```sh
python3 tools/party_trial.py plan 17 31
```

These invented seed IDs illustrate the format. In a local plan map each ID
to a distinct preselected reproducible start and A–D to four fixed characters.
Use 1–32 distinct IDs per sheet. Freeze the ordered list, assignments, setup
and policy before seeing results. Each CSV row plans **two complete parties**
from the same start with the same lineup. In the control all four play stock.
In the candidate only the focal seat may change that one decision against
three strongest stock CPUs. Restore the initial condition between arms.
Seats 0–3 each take a pair per seed. Two pairs start with each arm. The order
reverses on the next seed and the lineup rotates every two seeds.

Scale only after the checks above and a measured pilot show enough capacity
for the chosen precision. Use disjoint development and holdout seeds. Before
opening the holdout, fix its size, stopping rule, minimum useful gain and
interval method. Account for eight parties per seed and verify candidate
cost separately. Never extend a run in response to a promising score.

Reconcile every planned row locally. Record actual order, settings, winner,
tie, intervention count and failures for each arm. Keep zero-intervention
parties. Flag missing, duplicate, mismatched or failed arms. Do not replace
seeds, drop inconvenient pairs or claim success on an incomplete schedule.

Score the official winner 1 and others 0. If the game declares multiple
winners, divide 1 equally among them. Subtract control from candidate focal
score per pair, average the four differences per seed, then average across
independently sampled seeds. For example, predeclare a 95% bootstrap interval
by resampling **whole seed blocks**. Report seed count, both arm means,
difference, interval, ties and failures. Seats, repeated controls and fork
visits supply no extra independent samples. Require the lower bound to exceed
the predeclared gain on an adequately sized untouched holdout. Tiny samples,
unverified independence or an uncertain interval leave the result open.
Limit conclusions to the tested build, setting, board and roster.

[level]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/include/enums.h#L29-L34
[patch]: https://github.com/n64hub/mario-party-trinity-recomp/blob/9986d1172a5f33fa466df3746eae1878816fe6ab/mp3-patches/bowser_bomb.c#L1127-L1149
[cap]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/overlays/ovl_80_shared_board/101840.c#L1554
[frame]: https://github.com/mariopartyrd/marioparty3/blob/00e1059e2e14403dc5815887250e6deace7fd975/src/gameman.c#L143-L150
