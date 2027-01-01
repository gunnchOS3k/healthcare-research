# EX-01 · The cost of keeping resources open

Internal A01 exercise. Each of four plans already meets the frozen $3,600 scheduled-pay test. Introduce a **separate** hypothetical cap on overtime. Reuse the historical fictional days, even though they have already appeared in reports. Results measure the imposed rule on those days only.

**Finding.** Of 48 prespecified combinations at the four round reserve levels, 47 admit no option. None of the 24 strict choices fit. Only usual demand, a ten-minute reset, one allowed breach and a $1,000 reserve admit a plan. That plan adds a bay. No later day in that cell breaches the reserve. The 48 cells reuse the same days and are not independent observations. Do not interpret the fraction as a frequency of financial failure.

## Rebuild before checking the key

1. From [the original inputs](../../../projects/EX-01/) use the linked event model. Keep demand, turnover time and plan fixed for one 40-day calculation. Verify visits and regular payroll. Consumable kits are outside both payroll limits.
2. For each intake station use the last intake end. For each bay and reset worker use the last ready time. Charge only minutes after 600, once per staffed resource. The rate is 1.5 times scheduled shift pay divided by 600. A desk ten minutes late and one bay and reset worker each twenty minutes late cost $7.50 + $20 + $10 = $37.50. This assumes the worker stays until last use. It does not represent a labor agreement.
3. Use days 1–20 to choose the plan. Sort daily overtime costs from high to low. Round the first or second amount up to a whole dollar to permit zero or one overrun respectively. Compare the eligible plans by mean daily wait, then scheduled cost and name. Leave the choice empty when no plan qualifies.
4. Keep that choice unchanged on days 21–40. Tally over-budget days and largest excess. Try usual demand, 15 minutes, no allowed breach and a reserve one dollar below the lowest cutoff. Repeat at the cutoff. Explain what a finite earlier maximum can tell you about later dates.
5. Reconstruct the tables without viewing results. Run `shasum -a 256 -c inputs.sha256` and `python3 -B reserve.py replay` with a new directory. Compare using `diff -r results replay` and `python3 -B -m unittest -v`. A separate resource rollup agreed with the previous implementation, and all 960 linked daily waits matched within rounding. The original event engine was reused.
6. Propose a new, separately specified check with an overtime minimum per callout. Explain how it might change the resource ranking. Validate real work agreements, handover rules, arrivals and pay authority before any operational interpretation.
7. Present the board with one feasible and one infeasible case. Explain why accepting an overrun is a budget governance decision and why a separate reserve differs from the earlier combined-cap stress.

## Key

At $1,417 no plan qualifies under the strict rule in step 4. At $1,418 the extra reset worker qualifies. Day 11 required $1,417.13. Later, day 22 requires $1,519.73, exceeding the reserve by $101.73. The remaining 19 later days fit. [Resource costs](results/daily.csv), [whole-dollar cutoffs](results/thresholds.csv) and [decisions](results/decisions.csv) retain failures. Use fixed = 1 for the prespecified round levels. The additional rows audit each boundary and are not extra observations. [Design](design.md) documents known prior results and the limits on interpretation.
