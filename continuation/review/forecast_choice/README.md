# Would you use last month’s best forecast?

[Open the offline chart](index.html) · [Independent exercise](learn.md) · [Answer key](answers.md) · [Decision rules](design.md) · [Inputs and versions](inputs.sha256)

**For the fictional 112-day calendar, the answer depends on the cost of a shortfall.** With equal weights, three matches gives the lowest mean absolute error, 3.575 arrivals per service-day. Four prior weekdays gives 3.654. The three-match rule has 41.75 more units of total shortfall and 77.08 fewer units of excess prediction across 448 service-days. Their weighted losses tie at 925/501, about 1.8463, when the cost of excess is one. A higher weight favors four weekdays in this pair. Neither the weight nor the forecast loss represents a validated staffing cost.

## A choice with a deadline

At double weight, the previous block’s best method failed to have the lowest loss in any of the next three blocks. The loss totals in the last column sum only the last 84 calendar days. Each rule sees the same 336 service-days. Each forecast can still update daily.

| Policy | Block 2 | Block 3 | Block 4 | Total weighted loss |
|---|---|---|---|---:|
| Last completed block | Three matches | Prior week | Three matches | 2,117.33 |
| All completed blocks | Three matches | Four weekdays | Three matches | 2,050.83 |
| Fixed comparator | Four weekdays | Four weekdays | Four weekdays | 2,004.00 |
| Lowest after seeing outcomes | Prior week | Three matches | Prior week | 1,926.00 |

For this particular comparison retaining four weekdays costs 113.33 fewer loss units than reacting to the previous block and 46.83 fewer than using every completed block. This is one retrospective exercise. Three decisions on an overlapping forecast history cannot establish a stable advantage or sampling interval. An unseen calendar and an independently justified cost ratio are needed. The [separate capacity experiment](../forecast_holdout/README.md) holds total tickets fixed and addresses a different question.

## Verify

Run `python3 -B compare.py` and `python3 -B -m unittest` here. The first checks the frozen [calendar](../../../projects/AI-01/demand.csv) and [predictions](../../../projects/AI-01/results/predictions.csv), rebuilds them from past counts and compares the local exports byte for byte. The tests recompute the error parts from rounded predictions, check all 210 unordered crossings, remove access to current and future scores, and verify tie handling. Rebuild the supplements with `--write` only after preserving any changes. The dashboard uses no remote resources or personal records.

[140 error profiles](errors.csv) · [315 policy decisions](choices.csv) · [210 pairwise ties or exceptions](crossings.csv). Columns ending in 84 hold integer multiples of 1/84. Mean loss equals the weighted total divided by 84 and by the number of service-days. Shortfall is an amount, while the below count is a frequency. Both can move independently.
