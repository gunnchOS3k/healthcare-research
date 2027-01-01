# CP-02 · Worked checks

Use these after completing the [brief](../../../projects/CP-02/challenge.md). Check your counts before comparing ranks.

## First calculations

The 206 tract records contain 201 populated origins, 307,402 households and 18,435 without a vehicle. The no-vehicle totals are 14,036 for Lake, 2,320 for Porter and 2,079 for LaPorte. For the first tract and H2, compute 83 times the longitude difference of −0.1394962 and 111 times the latitude difference of 0.0955359. The resulting straight distance is about 15.70 km. The modeled trip is 59.06444 minutes.

At 30 daytime minutes, 40 baseline tract IDs contain 3,283 no-vehicle households. B adds 3,055 and C adds 1,707. The 98 shared additions give 3,055 + 1,707 − 98 = 4,664. Adding the baseline gives 7,947. The $75,000 price gives 4,664 / 7.5 = 621.87 per $10,000. Counting overlap twice would give 634.93. A+C gives 5,608 / 9 = 623.11, enough to reverse the comparison.

## Plan screens

The 32 daytime and 16 evening subsets at three cutoffs make 144 plan rows. Two windows times three cutoffs times three caps times four objectives make 72 decisions. The following apply at $90,000 and 30 minutes.

| Objective | Day | Evening |
| --- | --- | --- |
| Efficiency | B, 763.75 per $10,000 | A, 709.27 per $10,000 |
| Added subgroup | A+C, 5,608 | A+C, 5,608 |
| Added households | A+C, 67,278 | A+C, 67,278 |
| County floor | A+E, 38.06% | C+D, 23.71% |

A+E adds 4,991 in the daytime, giving up 617 relative to A+C. The lowest share rises from 23.71% to 38.06%. Evening H2 and B disappear. Evening baseline coverage falls by 883 to 2,400. The same A+C additions now yield 8,008 final instead of 8,891. Always report the baseline.

## New price

At $35,000 for B, A+B now costs exactly $90,000. It wins on subgroup additions with 3,901 + 3,055 − 363 = 6,593 and a final count of 9,876. It adds 57,560 of all household types. A+C still wins on all-household reach with 67,278. B leads efficiency at 3,055 / 3.5 = 872.86. A+E still protects the floor at 38.06%.

At 45 minutes A and B add 3,456 and 3,102 separately. Their overlap rises to 1,987 and their combined increment falls to 4,571. The baseline itself expands to 10,695, leaving fewer newly eligible households. Total coverage rises to 15,266.

## Troubleshooting

- Too many evening plans usually means closed candidates remained eligible. Filter sites before generating combinations.
- A count of 4,762 for B+C double counts shared tracts. Combine sets of IDs before weighting.
- If every plan has the same efficiency ordering as reach, check whether you divided by the entire cap. Each denominator is the committed plan cost.
- A floor near zero may indicate the regional denominator was reused for each county. Group by county first and include baseline in the numerator.
- A spreadsheet that gives different points after filling down may have shifted a site reference. Lock both the column and row for each partner.

[Inspect the program](../../../projects/CP-02/run.py) and [checks](../../../projects/CP-02/test_investment.py). A strong response separates household estimates from invented trips and proposes validating service windows, capacity and community priorities.

## Comparison check
1. Change travel limit from 20 minutes to 30 minutes. Keep daytime, nominal selection and partners A+C.
2. worst_retained on lines 2 and 4 — 1707 − (880) = 827. Interpret as additional no-vehicle households retained under the worst outage.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.