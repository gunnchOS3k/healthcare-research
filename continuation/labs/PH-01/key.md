# PH-01 · Worked key and troubleshooting

Use this after recording your own attempt. Counts should match exactly. Accept differences of 0.01 percentage point from rounding. Compare unrounded travel times when determining which tracts qualify.

## 1 · Denominators and margins

Lake's share is 14,036 divided by 195,130, or 7.1932%. For its margin, start from 1,079 squared. Subtract the square of 954 times the unrounded fraction 14,036/195,130. Take the square root and multiply by 100/195,130. The result is 0.5518 percentage points. The approximate 90% interval runs from 6.6413% to 7.7450%.

| Area | Share | Approximate 90% limits | Common household mix |
| --- | ---: | ---: | ---: |
| Chicago | 26.59% | 26.15–27.03% | 23.41% |
| Lake | 7.19% | 6.64–7.74% | 7.14% |
| Porter | 3.38% | 2.70–4.06% | 3.51% |
| LaPorte | 4.76% | 3.89–5.64% | 4.69% |

The Indiana count sums are 14,036 + 2,320 + 2,079 = 18,435 and 195,130 + 68,639 + 43,633 = 307,402. Their ratio is 5.9970%. The simple mean is 5.1126%. Giving the largest county, which also has the highest estimated percentage, the same weight as each smaller county pulls the simple mean down.

## 2 · Standardization

Pool households within each size category in the three Indiana counties. The totals, in size order, are 89,379, 104,651, 46,366 and 67,006. Dividing each by 307,402 gives weights of approximately 0.290756, 0.340437, 0.150832 and 0.217975.

For Lake, 8,626 of 57,803 one-person households have no vehicle, or 14.9231%. Multiplying by the one-person reference weight gives 4.3390 percentage points. The remaining contributions are 1.6681, 0.5847 and 0.5520 points. Sum the unrounded terms for 7.1437%. [All contributions](../../../projects/PH-01/results/strata.csv)

## 3 · Geographic model

Lake has 132 tracts, Porter 43 and LaPorte 31. Of 206 tracts, 201 carry positive household weight. The three hypothetical hubs are (41.52, −87.41), (41.52, −87.10) and (41.63, −86.79) respectively.

The first tract, 1400000US18089010100, has internal point (41.6155359, −87.2394962). Its three grid distances are 17.6841, 15.7006 and 37.3427 km. The Porter hub is closest. Multiplying the shortest distance by 1.25 gives 19.6258 km. The 10-minute wait shuttle would take 59.06 minutes in this model, so this row enters the 60-minute result but misses 45 minutes. [Route table](../../../projects/PH-01/results/routes.csv)

## 4 · Coverage and the unseen extension

| Trip at a 30-minute cutoff | Eligible tracts | All households in reach | No-vehicle households in reach | Share of no-vehicle households |
| --- | ---: | ---: | ---: | ---: |
| Car, no wait | 188 | 283,565 | 17,636 | 95.67% |
| Shuttle, 10 min wait | 40 | 71,764 | 3,283 | 17.81% |
| Shuttle, 15 min wait | 20 | 35,255 | 1,415 | 7.68% |
| Shuttle, 20 min wait | 6 | 12,205 | 462 | 2.51% |

At 15 minutes of waiting, a 24 km/h shuttle has 15 minutes of motion left, or 6 modeled route kilometers. Summing the no-vehicle households in those qualifying tracts gives 1,415. Divide by 18,435 for 7.6756%. The change need not be linear because tracts enter or leave as whole groups with different weights. The 15-minute wait is an extra exercise, outside the original [twelve comparisons](../../../projects/PH-01/results/scenarios.csv).

For the 10-minute wait at a 30-minute cutoff the three distance multipliers produce 34.06%, 17.81% and 8.70%. [Sensitivity results](../../../projects/PH-01/results/sensitivity.csv)

## 5 · Find the first failing check

| Symptom | Likely cause | Repair |
| --- | --- | --- |
| Regional share exceeds 20% | Chicago was included | Use the three county IDs beginning with 050 |
| Margin is huge or negative | Percent used instead of fraction | Inspect the stored value before formatting. Lake's p is about 0.07193. |
| Size contributions do not add correctly | Used local weights or omitted 4+ | Recalculate pooled weights and verify a sum of 1 per area |
| More than 201 qualifying tracts | Zero-household rows counted | Check the population condition before testing travel time |
| First route uses the Lake hub | County boundary treated as a wall | Minimize across the three distances |
| Coverage looks like a prevalence percentage | Wrong denominator | Divide by the entire regional subgroup, including households outside the cutoff |
| Little change when waiting increases | Compared distance directly with minutes | Convert kilometers to minutes, then add the wait |

**Two boundary tests.** An 8 km modeled route at 24 km/h with a 10-minute wait takes exactly 30 minutes and qualifies. Increasing distance by 0.001 km must disqualify it. A duplicate origin should stop the analysis before aggregation.

**Oral defense.** Explain how a large household count can coexist with a low share. Name a factual question you can answer with ACS data and a second question requiring local evidence. Explain why even a perfect match with the model output cannot establish how a specific person reaches care.

## Comparison check
1. Change listed closing time from Tuesday 14:00 to Wednesday 17:00. Keep 5 minutes walking each way, no delay and a 120-minute visit.
2. compatible_departures on lines 2 and 14 — 3 − (2) = 1. Interpret as compatible departures, route feasibility unverified.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.