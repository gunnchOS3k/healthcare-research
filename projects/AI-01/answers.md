# AI-01 · Worked checks and common mistakes

## First target

The first prediction uses information through Sunday, March 9. Meadow's previous week contains 7, 4, 6, 3, 5, 0, 0. The prior weekday predicts 7. The seven-day mean gives 25/7 = 3.5714. Four earlier Mondays give (7 + 5 + 8 + 6)/4 = 6.5.

| Lag in days | Earlier seven-day total | Distance from 25 | Candidate count |
| ---: | ---: | ---: | ---: |
| 7 | 26 | 1 | 7 |
| 14 | 30 | 5 | 5 |
| 21 | 26 | 1 | 8 |
| 28 | 30 | 5 | 6 |
| 35 | 31 | 6 | 8 |
| 42 | 24 | 1 | 7 |
| 49 | 32 | 7 | 6 |
| 56 | 25 | 0 | 4 |

Select lags 56, 7 and 21. Lag 42 loses the tie. The matched mean is 19/3 = 6.3333. On March 10 the realized count is 4. Only the seven-day mean undershoots. Its shortfall is 3/7, while the prior week's absolute error is 3.

## Reconcile the study

Each model covers 112 dates per service, 224 area-days per group and 448 overall. All four methods evaluated the same 14,207 arrivals. Do not sum these duplicate totals across methods. The four overall MAEs are 3.8951 for lag7, 5.4860 for mean7, 3.6540 for weekday4 and 3.5751 for neighbors3.

The seven-day mean loses to lag7 in all four pooled periods. It wins three of four low-volume comparisons. In the final low-volume block, 2.2015 versus 2.1964 is a narrow loss hidden by rounding to one decimal. Three matches miss 275 of 1,433 low-volume arrival units, or 19.19%. Five matches reduce overall MAE slightly but raise the low-volume shortfall share to 19.80%.

## Independent cost exercise

Charging an extra point per underforecast unit adds total shortfall divided by the number of area-days to MAE. For the low-volume group this yields 3.3533 points for mean7, 3.4256 for neighbors3, 3.5112 for weekday4 and 3.6607 for lag7. The primary MAE winner loses under the new penalty.

Multiply the difference in mean absolute error by 224. The three-match method saves about 8.6667 absolute-error units versus the seven-day mean but has 24.8571 more positive shortfall units. Equality requires a penalty of 1 + 8.6667/24.8571, about 1.349 per missed unit. A two-point penalty is above this crossover. No empirical cost has been established.

## Troubleshooting

If the first target is March 9, check the header and 63-day history. If lag 42 beats lag 21, verify the tie rule. If an estimate changes when only its target value changes, inspect the right endpoint of each history slice. If the overall shortfall percentage equals the average of the two group percentages, check whether you weighted by summed demand. If zeros disappear, check for a filter that treats zero as false.

[Reference implementation](run.py) · [Tests](test_forecast.py) · [Comparison table](results/summary.csv) · [Planning memo](memo.md)
