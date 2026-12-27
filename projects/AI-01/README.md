# AI-01 · Which forecast misses the most demand?

A planning team is comparing forecasts for tomorrow's arrivals in four fictional service areas. A method that looks good on average could leave the smaller services with a larger share of demand above forecast. Decide which error matters before comparing the models.

**Start here.** Download the [calendar](demand.csv) and try [the learning guide](learn.md). Use [the independent assignment](challenge.md) without reference answers, then compare your work with the [answer key](answers.md), [planning memo](memo.md) and [B05 manuscript](B05.md). All dates, counts and area names are synthetic.

## Calendar and decision rules

The file covers 175 consecutive days from January 6 through June 29, 2025. Each row holds an ISO date and four nonnegative arrival counts. Meadow and Harbor are preassigned to the low-volume group. Central and Market are high-volume areas. Zero is a real count in this exercise. The [generator](generate.py) uses weekday profiles, seeded bounded noise, a temporary rise, four isolated Harbor spikes and a Market weekend change. Recreating the calendar is optional. Running the generator overwrites demand.csv.

Use 63 previous days of one area's history for each next-day estimate. The first target is March 10. Update the history after each observed day. Four consecutive 28-day blocks show when a ranking changes. The primary comparison fixes four methods before scoring.

| Method | Forecast | Information to explain |
| --- | --- | --- |
| lag7 | Same weekday one week earlier | One observation |
| mean7 | Mean of the previous seven days | Seven observations |
| weekday4 | Mean of four preceding matching weekdays | Four observations |
| neighbors3 | Mean of three prior matching weekdays whose preceding weeks most closely resemble the latest week | Eight candidate dates, eight earlier seven-day totals, the current total and a tie rule |

## Reproduce

Use Python 3.9 or later with the standard library. Open a terminal in this directory. The tests check the generator, the saved predictions, date order, zero counts, ties and information leakage. The second command leaves original outputs intact. Without options the [program](run.py) writes to results. The input option accepts an alternative copy of the same complete calendar schema.

```sh
python3 -B -m unittest discover -v
python3 run.py --output scratch
python3 run.py --input demand.csv --output scratch/repeat
```

| File | What to inspect |
| --- | --- |
| [Forecast ledger](results/predictions.csv) | Each area's forecast origin, next target date, scored block, realized and estimated counts, absolute error, positive shortfall and selected lags in days |
| [Performance](results/summary.csv) | Overall, volume-group and area totals. These are different summaries of the same observations. Never add summary rows together. |
| [Window comparison](results/windows.csv) | Same measures in each 28-day evaluation block |
| [Neighbor sensitivity](results/neighbors.csv) | Change only the number of analogues to 1, 3 or 5 |
| [Automated checks](test_forecast.py) | Hand examples, data validation and reproducibility |

The days column counts area-days. MAE is mean absolute error in arrival units. WAPE is total absolute error divided by total actual arrivals, times 100. Bias averages forecast minus actual. Under_days counts strict underforecasts and under_pct divides by all area-days. Shortfall sums only the positive differences of actual minus forecast. Shortfall_pct divides that total by actual volume and multiplies by 100. Ratios with zero total demand are blank. Decisions use unrounded estimates, with outputs rounded to six decimal places. No individual attributes, measured unmet care or clinical outcomes are represented.
