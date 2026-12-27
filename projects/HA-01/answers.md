# HA-01 · Worked checks

Open this after your first attempt. Your own reasoning is the evidence to keep.



- **Visit 20.** Intake wait 10.3510 minutes, bay wait 3.2053, total about 13.5563. Exclude service and the visit's own cleanup. The bay stays unavailable for another ten minutes.
- **Usual demand.** Bay minus intake averages −11.8075 minutes. The bay loses on 42 days, including day 1. Negative differences favor the bay. A visit-weighted mean answers a different question.
- **Tiny fixture.** Intake ends at minutes 12, 6 and 12 for visits 1, 2 and 3. Bay order is 2, 1, 3. Bay starts are 6, 56, 96 in that order. Total waiting by visit number is 44, 0 and 88 minutes. The average is 44 minutes.
- **Independent check.** Day 1 has 28 visits. Mean queue times are 3.7060 current, 2.8191 extra intake, 2.9464 extra bay and 1.0154 both.
- **75% sensitivity.** Intake performs better by 2.56 minutes per visit at usual demand and 2.70 under surge. The smaller difference warrants testing nearby durations.
- **Oral defense.** A precise simulated difference can still rest on poor assumptions. Explain how the ranking changes with the service mix, then name the assumption your own experiment tested.

## Audit the intermediate calculations

On the three-visit example, station 2 first frees up at minute 6. Visit 3 waits four minutes for intake, then waits another 84 from minute 12 until minute 96. Adding turnover to each person's own waiting would overcount. A bay serves its next arrival after cleaning.

On the 80% usual-demand grid, the bay-minus-intake difference is 13.961712 − 14.109835 = −0.148123 minute before allowing for rounded inputs. The approximate lower endpoint is −0.148122 − 1.96 × 0.211659 = −0.563. The upper endpoint is 0.267. In the repeat the mean changes sign. Neither run resolves a small average advantage. In the original, 931 versus 1,277 of 20,218 visits waited over 60 minutes.

## Diagnose discrepancies

| Symptom | Inspect first |
|---|---|
| 40 daily visits on every run | Rates describe expectations. Draw gaps and discard the first arrival outside each block. |
| Visit 1 always reaches the bay first | Re-sort by intake completion with visit ID as tie breaker. |
| Means agree but interval differs | Use daily paired differences and the sample standard deviation. |
| Visits differ by policy | Generate once per day, then replay identical inputs. |
| Surge looks exactly like usual | Append the second stream before sorting, with unique visit numbers. |
| Wrong long-wait percentage | Divide the pooled visit count by all visits, excluding service from the wait. |

## What a defensible answer contains

State the decision, identify the paired denominator, explain the bottleneck, show at least one alternative conclusion and ask for cost and staffing data. A model can support an experiment without establishing a staffing policy.
