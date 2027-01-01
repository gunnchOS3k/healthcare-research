# PH-04 · Which allocation changes survive the uncertainty test?

![Scenario map in corridor order](results/area_map.svg)

The fictional corridor has 5,000 residents in West, 3,000 in Center and 2,000 in East. Population alone therefore assigns 20, 12 and eight hours from a 40-hour budget. With equal weighting of population and estimated need, Center retains 12 hours at all five **linked** assumptions. Allowing different unresolved fractions across the corridor opens both a loss and a gain. West loses hours and East gains hours in every profile at this budget and weight.

## Center sensitivity at 40 hours

| Weight on estimated need | Minimum hours | Maximum hours | Loss profiles | Unchanged | Gain profiles |
|---:|---:|---:|---:|---:|---:|
| 0% | 12 | 12 | 0 | 125 | 0 |
| 25% | 10 | 12 | 5 | 120 | 0 |
| 50% | 10 | 14 | 31 | 90 | 4 |
| 75% | 10 | 14 | 46 | 57 | 22 |
| 100% | 8 | 14 | 56 | 49 | 20 |

Each row uses five choices independently in each area, giving 125 combinations. The five linked profiles are contained within those 125. Counts reflect the selected grid and give no probabilities. All maps depict whole two-hour blocks. A stable block total can conceal a shift in unrounded share.

**Check a low case.** Let West, Center and East include 25%, 0% and 75% of unresolved cases. Projected need becomes 300, 300 and 530. With 20 two-hour blocks and equal weighting, quotas are about 7.655, 5.655 and 6.690. East receives the first remaining block. West and Center have exactly equal remainders, so the frozen West-first tie places the other block in West. The result is 16, 10 and 14 hours. Reversing that tie would move two hours to Center in this particular example.

**Interpretation.** Check the complete [profile ledger](results/profiles.csv) before quoting a distribution. Do not add area-specific minima drawn from different scenarios. Local definitions of need, unresolved-case patterns, tie preference, acceptable service floors, travel time and capacity require review. The [sensitivity table](results/PH-04.csv) measures allocations only. It supplies no maternal, pediatric, digital adoption or income-group outcome.
