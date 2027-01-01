# DH-01 · Answer key and diagnostic checks

Use after completing a prediction or a first build. Keep your own ledger. You should be able to explain every timestamp.

## Short trace

Minute 1 records zero angular speed across 60 packets. Minute 7 records no packets and has no speed value. The first can be a valid observation. The latter belongs in the missing-data log.

At 95% completeness, 60 × 0.95 = 57, so minute 3 passes exactly. Minutes 4, 7, 8 and 12 are held. At 90% the boundary is 54. Only minutes 4 and 7 are held. In both cases the four-minute policy has three batches with lags of 180, 120, 60 and 0 seconds each. The average is 90 seconds, or 1.5 minutes. The held windows happen to wait at most 60 seconds. Every-minute review has zero scheduling lag in this no-labor example.

## Full-hour clock

In the unshifted burst under the 95% rule, each of the first six slots is held. At width 2 and setup 45, minutes 1 and 2 close as a batch at second 120. The reviewer spends 45 + 2 × 5 + 2 × 25 = 105 seconds. Release is at second 225. Subtracting 60 and 120 gives lags of 165 and 105 seconds. The next batch is available at second 240, leaving 15 seconds idle.

At width 1, minute 1 starts at second 60 and completes at 135. Minute 2 becomes ready at 120 but has to wait until 135. Its lag is 210 − 120 = 90 seconds. The six held lags are 75, 90, 105, 120, 135 and 150. Minute 7 is complete but still encounters a backlog.

At width 4, four exceptions in the first batch take 45 + 20 + 100 = 165 seconds. The batch finishes at second 405. The first held lag is 405 − 60 = 345 seconds. You can now reconstruct the first three points on the workload plot.

| Width | Active seconds per session | Worst held lag across shifts | Held above 180 seconds across shifts |
| --- | ---: | ---: | ---: |
| 1 | 3,150 | 150 | 0 / 360 |
| 2 | 1,800 | 165 | 0 / 360 |
| 4 | 1,125 | 345 | 255 / 360 |

The two-minute policy is the least active one that meets the target. Removing setup costs leaves 60 × 5 + 6 × 25 = 450 seconds under every policy. The one-minute policy then has the smallest mean lag. A zero denominator for clean traces means that the breach fraction is unavailable.

## Seven-minute independent assignment

Restore minute 3 before grouping. The packet sequence is 60, 55, 0, 57, 56, 60, 0. Minute 3 was absent from the input, while minute 7 was explicitly empty. Preserve those reasons in separate fields. Both trigger review. Minutes 2, 3, 5 and 7 are held.

| Width | Batches | Active seconds | Lags by minute in seconds | Worst held lag | Count over 120 | Overrun |
| --- | ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 7 | 275 | 25, 50, 50, 25, 50, 25, 50 | 50 | 0 | 50 |
| 2 | 4 | 215 | 115, 55, 115, 55, 115, 55, 50 | 115 | 0 | 50 |
| 3 | 3 | 195 | 205, 145, 85, 180, 120, 60, 50 | 145 | 1 | 50 |

At 120 seconds choose width 2. The 120-second lag for minute 5 at width 3 is on time, while minute 2 misses. At 110 seconds only width 1 qualifies. A 90% cutoff holds just minutes 3 and 7. Under the original 120-second deadline, width 3 now qualifies with 145 seconds of active time and a worst held lag of 60 seconds. This apparent improvement follows from overlooking two partial windows under a looser rule. It supplies no evidence that the readings improved.

Doubling setup to 40 seconds at 95% makes width 1 the only feasible choice. Its worst held lag is 80 seconds. Widths 2 and 3 reach 135 and 165 seconds. At width 1, minute 2 finishes at second 190, delaying minute 3 by ten seconds. At width 2, the final partial batch is ready at 420 but the previous review lasts until 435. A robust test requires exactly seven processed slots, the last released at 505 in this width-2 stress case.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| The number of held slots changes when only width changes | Classify each expected minute before grouping. |
| The first batch in the burst seems too cheap | Setup occurs once per batch. Inspection and exception costs apply per slot. |
| Delays never exceed work plus batching time | The previous review can carry into the next batch. Use the later of ready and free. |
| A zero value is disappearing | Keep zero distinct from blank and count packet receipt separately. |
| Too few ledger rows | Restore missing keys before processing. Ensure the last partial batch closes at session end. |
| Your summary differs by a factor of 60 | Compare seconds with seconds. Only the original teaching summary reports lags in minutes. |

## Readiness check

Give yourself one point for each documented result. Preserve a complete expected schedule, reproduce an individual clock by hand, match the summary metrics, pass a partial-batch stress test, and defend a choice under a changed deadline. Ask a second reader to challenge one assumption. If a point is missing, return to that part of the exercise and save the corrected result with the explanation.

## Comparison check
1. Change competing task each six minutes from 0 seconds to 240 seconds. Keep one-minute batches and synchronized clocks.
2. late_actual on lines 2 and 8 — 596 − (0) = 596. Interpret as held minutes reviewed over 180 seconds late.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.