# C05 · Can an inaccurate counter change the rotation?

**Office exercise only.** In the main example, large errors changed neither the chosen rotation nor the ranking of two fictional roles. A second example changed both. Check whether an allocation is sensitive to the measurement before relying on the split. Even a perfectly balanced allocation can give badly wrong totals.

[Design](design.md) · [Primary evidence](sources.md) · [Publisher and human responsibilities](routes.md) · [Checks](verification.txt)

## The decision

The previous [WR-05 counting exercise](../../movement/results/WR-05.csv) used programmed pulse sequences. [Earlier transfer calculations](../workplace_tasks/design.md) applied their counts to schedules already selected by queue and duration rules. Here the counts influence **which blocks to exchange**. No new workers, signals or empirical measurements enter the comparison.

Each of two roles takes 14 of the 28 productive blocks on scheduling and reviews during the other 14. Keep the number of changes and cost per role fixed, cap uninterrupted assigned time at 90 minutes including idle time, then retain schedules with the least outstanding work, breaking ties by fewer unfinished scheduling tasks. Each completed scheduling minute carries one whole synthetic A or B count template. AB puts A in the first 14 productive blocks and B in the last 14. BA reverses them. The same template error repeats every time. This deliberate transfer does not establish a shared clock, movement burden, safety limit or relationship between the source exercises.

Choose the smallest absolute difference in estimated counts. Compare with balancing minutes alone, a guarded rule that minimizes the worst gap across a B-to-A ratio of 1 to 2, and a retrospective benchmark using programmed counts. The guarded interval was selected knowing the synthetic paces. It is an illustration, without independent calibration. If the differences in minutes assigned to the two roles are x for A and y for B, the normalized gap is |x + r y|. For a ratio r between 1 and 2 the signed value interpolates between the two endpoints. Its absolute value cannot exceed the larger endpoint magnitude. All ties follow the same duration, minute difference and earlier numeric exchange order.

## Check the main case by hand

Open [example.csv](results/example.csv). Use six changes, two minutes lost per exchange per role, AB, fixed pace, B paused for 20 seconds, uninterrupted 60-second files. From 22,308 balanced candidates, 13,026 meet the duration limit and 910 achieve the matched workload. Six scheduling tasks are still pending.

* At 20 samples a second, a minimum spacing of 5 samples (0.25 s) recovers A = 60 and B = 80. A spacing of 11 samples (0.55 s) leaves A at 60 and B at 44. The [error records](../workplace_tasks/results/errors.csv) show 36 B intervals missed, no duplicate detections or quiet-period hits.
* All four rules switch at blocks 2, 4, 6, 12, 16 and 25. Each role receives 93 A minutes and 103 B minutes. The label total is 93 × 60 + 103 × 80 = 13,820. The 11-sample estimate is 10,112. Each role loses 103 × 36 = **3,708** from its estimate, with zero change in the gap.
* The chosen assignment remains the same over the tested integer B counts from 0 to 180 at A = 60. Count calibration cannot be inferred from that stability.

## Challenge case selected after reviewing the grid

Use [secondary.csv](results/secondary.csv). Five changes, no lost minutes, BA, fixed pace, B paused for 20 seconds, one uninterrupted minute. Change spacing alone. Both detector choices have a 75-minute maximum assignment and four pending tasks. All 2,703 schedules satisfying the cap meet the same workload here.

| Spacing | Change blocks | A and B minutes, role 1 / role 2 | Estimated totals | Label totals | Signed label gap |
|---|---|---|---|---|---|
| 5 samples | 4, 8, 12, 21, 30 | 120 and 81 / 88 and 105 | 13,680 / 13,680 | 13,680 / 13,680 | 0 |
| 11 samples | 2, 7, 15, 21, 28 | 90 and 112 / 118 and 74 | 10,328 / 10,336 | 14,360 / 13,000 | +1,360 |

Role 1 minus role 2 goes from an estimated −8 to a labeled +1,360 on the second plan. For **that plan held fixed**, the estimated gap equals −28 × 60 + 38 × B. Its sign changes between B = 44 and 45. **Reopening the choice** at 45 selects a different plan. At B = 43, 44 and 45 the resulting signed label gaps are +1,600, +1,360 and +40. A one-count change can move the optimum discontinuously.

The guarded and minutes rules both choose blocks 5, 13, 19, 22 and 29 in this case, giving labels 13,700 and 13,660. The 40-count gap improves on the second detector decision but sacrifices the exact tie obtained with five samples. Revisit the earlier six-change example separately. The difference between the two examples cannot be attributed to one operating constraint because several changed together.

## Read the complete comparison

* [comparison.csv](results/comparison.csv) has 2,160 rows. Keys are `swaps, lost, sequence, pace, pause, spacing, window, offset`. Lost minutes apply to each role per exchange. Pause, spacing and window use seconds, offset uses samples. A plus sign joins block numbers. Reported and label gaps use role 1 minus role 2. The fields containing “true” refer only to programmed labels. Excess is the absolute label gap minus the best achievable absolute label gap under those constraints.
* Of 18 operating and order combinations × 120 detector settings, 968 changed the benchmark plan. Of those, 960 increased the absolute gap and eight tied the benchmark. In 467 rows the reported order of the two roles reversed relative to the labels on the selected plan. Another 218 reported ties concealed a nonzero label gap. These classifications can overlap with a plan change. The guarded rule beat the detected rule on absolute label gap in 723 rows, matched in 1,325 and lost in 112.
* To compare the two rules that ignore the detector, collapse repeated detector settings to the 18 combinations × two distinct label pairs. The guarded rule improved on balancing minutes in 18 of these 36 cases and matched in 18. It still fell short of the label benchmark in 11. These are design counts. Repeated weights and detector settings supply no independent worker sample or probability.
* [sweep.csv](results/sweep.csv) groups 3,258 integer cases into 391 intervals with the same winner. Keys are `swaps, lost, sequence, from_b, through_b`, bounds inclusive. Signed gaps use reference B = 80 with a pause and 120 without. A is held at 60. [pools.csv](results/pools.csv) preserves the nine roster denominators, [controls.csv](results/controls.csv) the historical checks. Import exchange strings as text in spreadsheet applications.

## Verify and challenge

Run inside this directory with Python 3 and the original private tree available. All calculations are offline. The tests regenerate all six tables in a temporary subdirectory and compare bytes. For an optional second copy use `python3 -B run_c05.py replay` and `diff -r results replay` in a working copy.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
```

The [local timestamp](frozen.txt) records the design and input freeze before new calculations. Hashes check file consistency. The [tests](test_reading_c05.py) also walk sample runs independently, build balanced schedules from alternating segment lengths, rescore all eligible plans without reducing equivalent candidates, recover individual assignments and verify every integer interval. The secondary illustration and summaries were added after examining the grid. No registration, independent field replication or research approval is implied.

**Oral defense.** Why could agreement on the split conceal a material error? Equal template minutes make common errors cancel in the difference, even as both totals drift. Would they cancel under role-specific sensor drift? That requires separate estimates. A human review would need independently timed observations by multiple raters, documented disagreements, held-out task speeds, pauses, devices and workers, error by role and task, real assignment feasibility and separate evidence on outcomes. Any workplace use would require appropriate permissions and worker input. No eligibility, risk, productivity, injury or implementation conclusion follows here.
