# VC-01 · Worked checkpoints and troubleshooting

## Year and first month

The 12 service months contain 12,000 member-months, 1,200 visits and $114,000 of outside spending. There are seven months at or above 90. The $120,000 benchmark exceeds baseline outside spending by $6,000.

In month one both plans incur $6,000 + 75 × 90 = $12,750. Per-visit revenue is 140 × 90 = $12,600, a margin of −$150. Linked ordinary revenue is 14 × 980 × 0.96 = $13,171.20, a margin of $421.20. Neither default plan collects ordinary cash in month one, so each closes at $17,250.

## Annual comparison

Annual costs total 12 × 6,000 + 75 × 1,200 = $162,000. The visit arrangement earns $168,000. Its margin is $6,000 or 3.57%. At 50% sharing and baseline spending the linked calculation is as follows.

| Item | Dollars |
| --- | --- |
| Earned ordinary payments | 169,131.20 |
| Half of the 6,000 difference | 3,000.00 |
| Adjusted revenue | 172,131.20 |
| Margin after provider costs | 10,131.20 |

The linked margin rate is 10,131.20 divided by 172,131.20 = 5.89%. The linked arrangement has a $4,131.20 earned advantage.

## Default cash trail

With a three-month linked lag the first three balances are $17,250, $4,125 and −$9,675. Month four receives $13,171.20 and pays $13,200, deepening the gap by $28.80. The minimum is −$9,703.80 in month four.

At month 12 the ordinary amounts from months 10–12 sum to $41,025.60. Adding the pending $3,000 settlement gives $44,025.60. Closing cash equals 30,000 + 10,131.20 − 44,025.60 = −$3,894.40. By month 16 cash is $40,131.20. The visit arrangement closes month 12 at $20,600 and month 16 at $36,000.

Changing lag to one leaves linked margin unchanged and raises month 12 cash to $23,960. Changing outside spending to 120% at half sharing makes the settlement (120,000 − 136,800) × 0.5 = −$8,400. The linked margin becomes −$1,268.80. At any fixed lag that settlement is still unpaid at month 12, so outside scaling cannot change that month's cash.

## New assignment

With a two-month lag, 25% sharing and 110% spending the settlement is (120,000 − 125,400) × 0.25 = −$1,350. Cash moves in month 15. Linked margin is $5,781.20, which falls $218.80 below the comparator. Closing cash at month 12 is $9,545.60 and pending is $26,235.60. The low point is $3,496.20 in month 3, compared with the visit low of $16,225. No closing balance is negative. Final cash is $35,781.20.

To tie the visit margin, the settlement must remove the $1,131.20 ordinary advantage. A quarter share needs a spending excess of 1,131.20 / 0.25 = $4,524.80. Add this to the $120,000 benchmark to get $124,524.80. This algebraic threshold allows cents even though the scenario grid uses whole percentage points.

## Repairs

- **Numbers appear as formulas.** Reimport the inspected template with the correct delimiter and formula evaluation. Check that S2 holds 3 and F2 calculates 12750.
- **Two settlements appear.** Month 12 records the amount as earned. Only the later settlement date changes cash.
- **Every linked payment is small.** S2, T2 and U2 use plain numbers. Enter 50 for half sharing because the formula divides by 100.
- **Cash declines during runoff.** Check that no monthly operating cost enters after month 12. A negative signed settlement can legitimately reduce cash.
- **Margin rate appears as 589%.** When using percentage formatting, divide margin dollars by revenue once and let the display apply the factor of 100.
- **A small negative pending value looks surprising.** With one month of lag and full sharing at 120% spending, $13,171.20 is due in and $16,800 is due out. Net pending is −$3,628.80.

[Annual comparison](../../../projects/VC-01/results/summary.csv) · [Monthly detail](../../../projects/VC-01/results/cash.csv)

## Comparison check
1. Change outside spending multiplier from 100% to 200%. Keep no extra visits, 100% collection, four-month settlement lag and 50% downside.
2. linked_low_usd on lines 2 and 4 — -16868.8 − (-9703.8) = -7165.0. Interpret as lowest linked balance in USD.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.