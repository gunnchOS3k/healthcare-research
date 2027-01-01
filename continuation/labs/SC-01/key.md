# SC-01 · Worked checks

Compare your own outputs to these calculations after completing the [brief](../../../projects/SC-01/challenge.md). If totals diverge, inspect the first mismatched receipt before changing the policy rule.

## Prices and timing

A single order costs 40 × $10 = $400. A split costs 20 × $10 + 20 × $11 = $420. A $12,000 cap funds at most 30 single or 28 split orders. Spending $11,760 leaves $240 and a split order cannot be divided further.

The first four days of run 1 under single sourcing at point 70 with $12,000 should look like this.

| Day | Demand | Receipts | Closing | Position before order | Ordered |
| --- | --- | --- | --- | --- | --- |
| 1 | 19 | 0 | 81 | 81 | 0 |
| 2 | 22 | 0 | 59 | 59 | 40 |
| 3 | 20 | 0 | 39 | 79 | 0 |
| 4 | 14 | 40 | 65 | 65 | 40 |

Day 3 still has 40 open units. Day 4 receives those units before demand and commits a late shipment for day 10. The first four days accrue 244 closing unit-days, or $9.76. The starter uses a different trajectory for its next check. At point 30 and $11,000, single sourcing in run 1 serves 834 of 1,174 requests, loses 340 units on 23 days and spends $7,600. Nineteen lots plus the 100 opening units give 860, exactly 834 served plus 26 left and zero outstanding.

## Policy and pairing checks

Three budgets times two shock patterns times five points times two source choices make 60 policy rows. There are 6,000 trajectories, 240 daily ledger rows, 30 paired comparisons and 18 decision rows. Each policy faces 120,549 requested units.

For single at 110 and $12,000, total lost units are 632. Fill equals 100 × (120,549 − 632) / 120,549 = 99.47573%. Average shortage days are 0.76. The two delay settings coincide for single sourcing because A's calendar is unchanged.

| At $12,000 and 98% | Lowest mean holding | Fewest mean shortage days |
| --- | --- | --- |
| Independent | Split 90 at $120.57 | Split 110 at 0.72 |
| Shared | Split 110 at $162.93 | Single 110 at 0.76 |

Independent split 90 fills 98.94% versus 97.89% for single 90. At 110, the split-minus-single mean days difference is −0.04. Its standard error is 0.12943, so the approximate interval runs from −0.294 to 0.214. Splitting won 35 times, tied 38 and lost 27. The small mean difference could reflect simulation noise.

Under shared delays at point 110, the difference is 1.36 − 0.76 = 0.60 days. The interval is 0.417 to 0.783. Splitting tied 63 times and lost 37. Both sources now deliver together and the more expensive split can hit the cap earlier. At $11,000 no policy clears 98%. A model that selects a policy there probably ranks before filtering.

## Unseen eight-day case

All policies order on day 1 after closing at 18. Single sourcing receives all 40 on day 7. Splitting under independent delays receives 20 on day 3 and 20 on day 7. With shared delays both halves arrive on day 7.

| Measure | Single, either setting | Independent split | Shared split |
| --- | --- | --- | --- |
| Closing stock | 18, 8, 0, 0, 0, 0, 25, 20 | 18, 8, 16, 6, 0, 0, 5, 0 | 18, 8, 0, 0, 0, 0, 25, 20 |
| Lost units | 32 | 12 | 32 |
| Shortage days | 4 | 2 | 4 |
| Holding dollars | $2.84 | $2.12 | $2.84 |
| Committed | $400 | $420 | $420 |
| Blocked days | 0 | 2 | 0 |

The split independent path has 20 outstanding units and no stock on days 5 and 6. Position equals the reorder point so both reviews trigger, but the budget is exhausted. Day 7 cannot trigger another eligible review. The 82 requested units minus 12 lost give 70 served, using all 30 initial plus 40 purchased.

## Troubleshooting

- Demand differs between sources when the random generator runs inside an order branch. Create the entire dated input before evaluating choices.
- An order on day 3 of the first trace means the calculation may omit scheduled deliveries from position.
- Missing units in the conservation equation often mean a collision of two shipments on one date. Add quantities to the date instead of replacing them. Include receipts due after the horizon in ending open units.
- Averaging run-level percentages gives each run equal weight. The specified pooled measure gives each requested unit equal weight.
- An interval with the opposite sign can mean you subtracted split from single. Always record split minus single before averaging.

Compare with the [implementation](../../../projects/SC-01/run.py) and [tests](../../../projects/SC-01/test_inventory.py). A defensible decision acknowledges the synthetic inputs, the potential for low inventory to indicate failed replenishment and the need for separate assessment of severe shortfalls.

## Comparison check
1. Change order lot size from 20 units to 40 units. Keep supplier B at $10 per unit and 0% sharing probability.
2. difference_days on lines 2 and 4 — -3.382500 − (-1.087500) = -2.295000. Interpret as average shortage days, split minus single.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.