# HQ-05 · Check the arithmetic and argument

## Rebuild

| Phase | Forms filled / eligible | Minutes | Mean | Raw verdict |
| --- | ---: | ---: | ---: | --- |
| Baseline | 96 / 120 | 1,560 | 13.0 | Under completion target |
| Prompt | 114 / 120 | 1,980 | 16.5 | Adds 3.5 minutes |
| Revised | 114 / 120 | 1,680 | 14.0 | Meets both at equality |
| Follow-up | 116 / 120 | 1,620 | 13.5 | Meets both before audit |

One reclassification reduces the revised percentage to 113/120, or 94.17%. In follow-up the team could lose two forms before falling below target. Three content failures leave 113 verified forms. Week 14 has a measured zero failures. Weeks 1–12 have no such information.

**Time charts.** Among the four revised weeks, weeks 10 and 11 meet both targets separately. In follow-up weeks 13–15 pass before audit and only week 14 passes after it. The phase decision weights by form count. A weekly pass count answers a different question.

## Stress checks

| Checks passed | Prompt | Revised | Follow-up |
| --- | ---: | ---: | ---: |
| 12 alternative threshold pairs | 2 | 4 | 6 |
| 8 single-week omissions | 0 | 5 | 8 |
| 30 hypothetical loss and time pairs | 0 | 1 | 9 |

The revised decision fails if week 3, 10 or 11 is omitted. Without week 3, the baseline becomes (1,560 − 350)/(120 − 25) = 12.7368 minutes, making 14 minutes too slow. Without week 10 the completion fraction becomes 85/90. Without week 11 it is 82/87. Those two failures are about completion.

The separate challenge leaves 114 filled and correct forms among 120. Thirty seconds adds 0.5 minute and gives exactly 14 minutes. Both constraints pass. At 31 seconds the mean becomes 14.0167 minutes, which fails even though both means round to 14 whole minutes.

## Troubleshooting and defense

If you obtain 94.9% for the revised phase, inspect whether you averaged weekly percentages. If the time change is always zero, lock the reference cell. If every early period has an audited rate, check your blank handling. If a revised period fails at exactly 95% and 14 minutes, inspect strict versus inclusive comparisons.

A defensible choice is another small fictional test using content checks in every phase and measuring extra work consistently. A passing score cannot establish clinical benefit. Compare with the [decision memo](../../../projects/HQ-05/memo.md), [model](../../../projects/HQ-05/run.py) and [automated checks](../../../projects/HQ-05/test_quality.py).

## Comparison check
1. Change error detection from detect all to miss every second error. Keep 2 minutes per alert.
2. verified_pct on lines 2 and 5 — 93.333333 − (96.666667) = -3.333334. Interpret as verified percent, change in percentage points.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.