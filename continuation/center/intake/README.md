# Reopening eight rooms while the office still has work

[Try the interactive case](explore.html) · [Independent practice](Rebuild.zip) · [Seven steps](learn.md) · [Answer key](answers.md) · [Executive rehearsal](memo.md) · [Prior work and policy checks](evidence.md)

**A01 • synthetic extension, 1 January 2027 UTC.** Once a room is clean, can another visit begin immediately or must an office worker first record its completion? Requiring a post shifts which resource is useful. The comparison holds arrivals, opening visits and prices constant. The model pays all shifts and completes every audit. It supplies no permission to change actual room release.

## Read the main comparison

At minute 2880, replay the congested history with ten new arrivals per day for three days. Reduce cleaning from 45 to 30 minutes with a cart or extend office coverage by two hours. Each upgrade initially adds $96 per day. Paid days can diverge. Positive wait differences below mean **cart takes longer than relief**.

| Release after | Regular mean min | Cart mean min | Relief mean min | Cart minus relief, approximate simulation interval | Cart minus relief, mean cost |
|---|---:|---:|---:|---:|---:|
| Cleaning | 1.18 | 0.78 | 1.18 | −0.41 [−0.48, −0.33] | +$131.66 |
| Office post | 89.25 | 42.29 | 8.08 | +34.21 [30.60, 37.81] | +$214.22 |

Each mean is over 256 paired streams. Under posting, relief is faster in 205 streams, the cart in 24, with 27 ties. The cart increases the share waiting over an hour by 3.48 percentage points. The paired shift between rules is +34.61 minutes [30.98, 38.24]. The two half estimates are 36.03 and 33.19. The separate estimate is inside the ±15-minute practice screen. Calling this a clear reversal of preference between the upgrades would be unjustified.

The congested opening has one waiting visitor. Separating the clocks places that visit 495 minutes earlier in both upgrades. Total old wait therefore differs across rules, yet cart and relief match within each. In the linked case the cart needs one more paid office day on all 256 trials. The daily cart fee that ties mean cost with relief is about $37.54. This is an accounting threshold under fixed timing.

At six arrivals daily the paired wait difference vanishes. At fourteen with the congested history, the linked cart adds 151.84 minutes on average against relief. All 256 linked cart runs miss hour 168, compared with zero relief runs. Even with relief, average wait exceeds four hours. Small differences in the primary comparison should not obscure this overload. Across all six history and volume combinations, neither pair of rules meets the prespecified criterion for opposite aggregate directions.

## A reserve decision on fresh streams

A separate [exploratory design](reserve.md) fixes choices on the initial sample and tests them on stream indices 256–511. It adds cleaning times of 35, 40 and 45 minutes. The last is a fee-only control. With the congested history and ten new arrivals daily, regular staffing first covers all training shortfalls at $4,403. Relief requires $4,506 and the cart $4,787. Once relief qualifies, posting selects relief and cleaning alone selects regular staffing. No tested speed or reserve selects the cart at $96. Feasibility is the same under both rules here. The decision changes because the service outcomes differ.

The [decision table](evaluation/choices.csv) contains 56 combinations including 16 holds. None of the 40 selected scenarios has a budget or deadline failure on the fresh streams, with considerable reuse of the same plan and inputs. They are not 40 independent replications. See [the option summaries](evaluation/policies.csv) and [raw follow-up runs](evaluation/streams.csv). Simulation variability within these assumptions cannot measure real input uncertainty.

## Reproduce

From this folder use Python 3 with the standard library, normal assertions enabled. Use new output paths for each build. Unpack the practice ZIP separately to work without the solutions.

~~~sh
python3 -B -m unittest discover -v
python3 -B model.py rebuilt
python3 -B reserve.py fresh
python3 -B explore.py view.html
~~~

- The [frozen design](design.md) and [input hashes](frozen.sha256) identify the source tables. The extension matches 13 measures in each of [1,776 old options](results/controls.csv). The [follow-up hashes](reserve.sha256) pin the model and earlier runs. The design chronology describes a local sequence, with no third-party registration.
- Inspect [arrivals](results/arrivals.csv), [every arm](results/runs.csv), [selected visits](results/visits.csv), [charges](results/days.csv), [means](results/policies.csv), [cost and wait contrasts](results/contrasts.csv), [pairs](results/paired.csv) and [rule differences](results/interaction.csv). New wait is in minutes. In contrasts the deadline count is the difference in **on-time** finishes, while summaries count misses. Day one starts at zero. A visit key is local to a run.
- [Independent algorithm](test_model.py) reads the learner archive and scans the clock in five-minute increments. [Evaluation tests](test_reserve.py) separately select plans from unrounded integer totals, check cash and replay additional streams. These checks assess software agreement. Independent human reproduction, observed event data, cost validation and decisions on suitability, attribution and release remain outstanding.
