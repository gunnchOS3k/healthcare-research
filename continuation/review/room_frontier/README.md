# OR-01 · Did the room start sooner?

[Open the simulator](index.html) · [Independent practice ZIP](practice.zip) · [Seven stages](learn.md) · [Answers and oral defense](answers.md) · [Frozen design](design.md) · [Publisher checks and evidence](sources.md)

**The same fictional schedule can look more punctual even as actual starts move later.** Compare 15 extra minutes with zero in the original one-bed linked lists. Among the 650 bookings that finish under both schedules, lateness relative to each schedule falls by 5,244 minutes in total. Actual starts move later by 8,526 minutes in total. Another 121 bookings finish only with the extra spacing and 87 only without it. The matched subset describes a change in timing among joint completions. It omits a real difference in modeled cancellations.

## Use the two clocks

Open the HTML locally. Select **Compare clocks**. Each overtime minute scores one point. A cancellation scores 60, a delayed start minute scores 0.25 and a blocked minute has no extra weight. Lower scores are preferred. This is an invented preference scale. The start clock includes only completed bookings. Each score divides by all original bookings.

| Start reference | Lowest on original 1,023 bookings | Lowest on new 1,003 bookings | Extra points per new booking from retaining original choice |
|---|---:|---:|---:|
| Current buffered appointment | 15 min | 20 min | 0.113161 |
| Fixed 80-minute grid | 0 min | 0 min | 0 |

The separately seeded lists use the same generator. No complete list repeats among the original, earlier extension and new samples. This is a synthetic comparison with a hindsight benchmark. A different site, workload or preference could reverse these rankings.

* **Find a tie** sets the cancellation penalty to 118. The 15 and 20 minute schedules then tie on the buffered clock. Increase the penalty by one to see why preventing one more cancellation matters.
* **Count blocking** moves the buffered winner to 25 minutes at 60 points per cancellation. Blocking can contribute to overtime and delay. Giving it additional weight expresses another priority and may count related burdens twice.
* Choose a bar to inspect its plan. The bars show the full winning intervals between 0 and 240 points. Adjacent intervals include shared endpoints. The day replay shows blocked transfers, cleaning and bed release. No canceled booking consumes room time.

## What was checked

The new engine uses no previous simulation code. It reconstructs the [200 original lists](../../../projects/OR-01/cases.csv) and compares every field of 7,200 daily rows, 216 first-day events and 36 summaries including the original paired intervals. The [24 two-day settings](../../extensions/ops/results/OR-01.csv) also match including intervals. For the [60 access restrictions](../overflow/results/totals.csv), checks cover original count, failed attempts, unresolved bookings, overtime, blocking, start delay and earlier score. Twelve configurations overlap these two extensions, giving [72 separate control settings](results/earlier_controls.csv). Their two-day retry rules are excluded from the single-day simulator.

[Totals](results/totals.csv) cover 72 single-day model settings across both samples. The late column counts cancellations for excessive delay. Delay sums start lateness among completed bookings. Displacement includes moved appointment times. Common, gained and lost compare completions with zero buffer within each matched setting. The efficient flag compares overtime and cancellations. The other two flags add blocking and one timing metric.

[Thresholds](results/thresholds.csv) contain 1,296 exact interval rows. A blank interval with can_win equal to zero means that another choice always scores lower. Intercepts and [transfer](results/transfer.csv) regret numerators are in quarter points. Divide regret by four and by the new scheduled count. The 324 transfer rows include both clocks even when start weight is zero. Rows are scenarios, never independent studies. [New lists](results/new_cases.csv) are a separate test input.

## Reproduce offline

Use Python 3.9 or newer in this folder. Choose a fresh output directory. The page is self-contained. Its reference links use the original folder layout.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run.py replay
diff -r results replay/results
cmp index.html replay/index.html
cmp practice.zip replay/practice.zip
```

[Six tests](test_frontier.py) passed. They check exact regeneration, hand calculations, minute-by-minute occupancy, cutoff equality, all integer penalties and pairwise crossing points, matched selection and transfer regret. [Browser verifier](browser.cjs) separately replays all 14,400 day settings in JavaScript and checks three screen widths with local Chrome and Playwright. Chrome passed all 14,400 day simulations, 144 settings at each of 1,366, 390 and 320 pixels, the presets and keyboard checks. Human accessibility review remains open.

The model has no actual arrival times, real resource prices, staffing constraints or validated cancellation preferences. The fixed grid is a hypothetical evaluation standard. No clinical guidance, submission readiness or journal permission is inferred.
