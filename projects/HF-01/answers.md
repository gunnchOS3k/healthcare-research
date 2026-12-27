# HF-01 · Worked checks and troubleshooting

Open after saving a first attempt. A correct final choice alone is insufficient. Your ledger, constraints and explanation must agree.

## Reference case

1. **Uptake.** 18,000 × 6 / 60 = 1,800 potential hours per year. At 50% uptake, 900 hours are released. At 55% conversion, 495 paid hours disappear. Those hours count once, at $50 each. Year 1 savings are $24,750. Fee plus training totals $34,000. Net year 1 is −$9,250.
2. **Later years.** At 80% uptake, 1,440 hours are released and 792 avoided, worth $39,600. With a $30,000 fee the net is $9,600. At 1,000 / 1,440 = 69.444% conversion the ceiling starts to bind in a mature year. Year 1 has only 900 released hours, so this cap cannot bind there.
3. **Subscription.** The six flows are −5,000, −9,250, 9,600, 9,600, 9,600, 9,600. Their sum is $24,150. The present value of the year 1 flow is −$8,809.52. Adding equipment and all discounted years gives $18,610.60. The gross budget margins are +$65,000 capital and +$1,000 operating.
4. **Purchase.** The flows are −88,000, 12,750 and four payments of 31,600. The net cash total is $51,150. NPV is $30,859.08. Capital margin is −$18,000. Operating margin is +$23,000. At $88,000 capital, purchase fits exactly and wins under expected adoption and 55% conversion.
5. **Boundary checks.** With base budgets at 0% and 35%, manual wins. At 75%, subscription wins with $62,303.82 NPV. Purchase is blocked by the same capital constraint at every conversion. Under expected uptake the continuous subscription break-even is about 48.493%. A five-point grid first shows positive value at 50%. At slow uptake those values are 63.334% and 65%.
6. **Grid check.** There are 252 distinct input combinations and 12 groups. Manual wins 149 times, subscription 19 and purchase 84. Exactly 23 manual choices coexist with at least one unaffordable positive-return investment. The fractions of grid cells are sensitive to how we chose budget values.

**Independent arithmetic check.** The purchase option saves $22,000 in fees at each of five year-ends. Discount these five differences at 5% and subtract the extra $83,000 initial cost. The result is $12,248.48. This equals purchase NPV less subscription NPV before applying constraints. It depends on the two contracts sharing identical benefits and training costs.

## Four-year independent assignment

| Field | Subscribe | Purchase |
| --- | ---: | ---: |
| Capital margin | +$59,000 | $0 |
| Operating margin | −$1,000 | +$16,500 |
| Year 0 net | −$6,000 | −$65,000 |
| Year 1 net | −$1,700 | +$15,800 |
| Annual net in years 2 through 4 | +$14,675 | +$32,175 |
| Four-year NPV | +$31,523.52 | +$36,046.69 |

At 70% conversion, year 1 releases 750 hours and removes 525. Later years release 1,062.5 and remove 743.75, just under the cap. Multiply the hours avoided by $52 to obtain $27,300 and $38,675. Discount the annual net amounts at 4%, leaving equipment at full cost. Purchase is feasible and wins. A $1 reduction in the capital limit removes purchase. The subscription still fails the annual spending test, so no amount of conversion alone can restore either option.

Purchase NPV equals −$938.66 at 50% conversion and +$910.61 at 51%. The unrounded break-even is about 50.508%. The cash-only model does not assess whether staff can actually remove the paid hours. A defensible memo would request a shift-level feasibility check and compare another possible use of the full equipment budget.

## If your result differs

| Symptom | First thing to check |
| --- | --- |
| Base subscription looks profitable in year 1 | Training and annual fees both apply. Capital is separate. |
| Both options always qualify | Compare each gross spending column against its own limit before subtracting savings. |
| A small NPV mismatch | Keep full-precision flows. Discount by the year number, with no time offset for year 0. |
| The 75% case generates $54,000 each mature year | Cap at 1,000 paid hours before valuing the savings. |
| Results depend on loop order | Copy the base scenario. Reset both budgets and the uptake path for each run. |
| The answers seem right but a test fails | Check the expected field names, rounding to cents and fixed tie order. Compare the first mismatched ledger row. |

## Readiness check

Score one point each for a traceable ledger, correct constraints, independent threshold calculation, a boundary test with a reasoned prediction, and a defensible memo that names uncertainty. Repeat the missing activity before declaring the rebuild complete. Have a reviewer change one input and ask you to predict and explain the new result. Store their feedback with your own output.
