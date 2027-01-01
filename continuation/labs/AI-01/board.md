# AI-01 • Board discussion · Synthetic exercise
## 1. Decision
Predict tomorrow’s arrivals using only past data. Check whether the best overall forecast repeatedly misses demand in smaller service areas.
## 2. Evidence
# Operations memo · Define the consequence of a miss

**Recommendation for the fictional planning team.** Compare the four-weekday mean and the three-match model in another unseen period. Keep the seven-day mean as a low-volume comparator. Ask the team to set the cost of a missed arrival relative to an excess forecast before selecting a method.

The three-match estimate reduced overall mean absolute error from 3.65 to 3.58 arrivals per area-day compared with the four-weekday average. Yet its total positive shortfall increased from 898.25 to 940 arrival units across 448 area-days. This comparison treats expected counts as fractional. It cannot identify an individual who went unserved.

| Low-volume areas | Mean absolute error | Underforecast frequency | Shortfall / arrivals |
| --- | ---: | ---: | ---: |
| Prior week | 2.44 | 39.73% | 19.05% |
| Seven-day mean | 2.24 | 47.32% | 17.46% |
| Four weekdays | 2.32 | 45.98% | 18.67% |
| Three matches | 2.20 | 50.00% | 19.19% |

Underforecast frequency counts days when the forecast was below realized demand, out of 224 area-days.

A smaller average miss can mask larger aggregate shortfalls. Ask for both measures by area. A service-volume split cannot establish demographic fairness. Pause the comparison if dates are missing, zeros are silently discarded or later outcomes enter a forecast. In the next simulated period, compare the selected rule against a simple baseline without changing the scoring rule afterward.

[Model comparison](../../../projects/AI-01/results/summary.csv) · [Performance by period](../../../projects/AI-01/results/windows.csv) · [Study draft](../../../projects/AI-01/B05.md)


## Evidence to put on the board
Read shortfall_pct from lines 2 and 3 of comparison.csv. The values are 6.51087492 and 8.91914449. Change forecast rule from same weekday one week ago to mean of the previous seven days. Read as shortfall as percent of arrivals, change in percentage points. This is a practice contrast.

## Cost, distribution and next measurement
Allocate the same float pool under each forecast. Which small service runs short even when overall error falls?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about setting is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Healthcare analytics and artificial intelligence • Informatics. Intended deliverable — Time-ordered forecast benchmark and error chart. The current exercise is reference + stress test. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.