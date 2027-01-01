# When the stated rule and the arithmetic disagree

Private source checks • [Read the two papers](sources.md) · [Precalculation decisions](design.md) · [Additional observations](crosscheck.md) · [Try the exercise](practice.md) · [Answer key](answers.md)

These two reports were present on the supplementary topic pages but missed a two-group screen of title words. Reviewing the actual methods identified useful limits on both comparisons. The original search result remains visible. No source values were used for calibration.

## G03 • Weekly crowding time

The [urgent care simulation](https://pmc.ncbi.nlm.nih.gov/articles/PMC13872075/) names seven hours and 560 minutes in Table 3. Seven hours equals 420 minutes. **Use 560 minutes when interpreting the highlighting in Table 4**, whose note explicitly identifies that threshold. Treat 420 only as a sensitivity test. Do not infer which criterion the investigators originally intended.

| Occupancy tolerance in the model | Absolute printed gaps above 560 minutes | Above 420 minutes | Additional pairs |
| --- | ---: | ---: | ---: |
| 100% | 0 | 2 | 2 |
| 115% | 6 | 10 | 4 |
| 130% | 6 | 11 | 5 |
| Total | 12 | 23 | 11 |

There are 21 unordered pairs at each tolerance. These are repeated contrasts of a shared set of strategies, not 63 independent replications. Passing a magnitude screen cannot establish a meaningful difference under the study definition. That assessment also requires the interval evidence. A duration in crowded conditions does not establish paid staffing hours or a cash saving.

### A second inconsistency

Within a tolerance, subtracting offsets relative to the same baseline must reproduce each difference if all comparisons use the same mean per strategy. **44 of 45** nonbaseline contrasts agree exactly. At 130%, the consultant–resident strategy is 56 minutes below baseline while the resident–nurse strategy is 479 minutes above it. Their implied difference is 535 minutes. The displayed entry is 353. Even the one-minute allowance cannot reconcile the 182-minute gap. Both values remain below 560. Only the implied value exceeds 420, raising the lower-threshold count to 24 across tolerances. No implied pair changes its classification at either threshold with a one-minute perturbation.

See [summary](weekly.csv), [sensitive contrasts](sensitive.csv) and [exception](cycles.csv). Require the actual scenario means, paired runs, time conversion, importance rule and interval method before borrowing a threshold. Do not substitute an inferred entry in the source.

## B05 • Forecast demand and facility choices

The [Kota Bandung analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488113/) describes 188 existing sites and up to 89 additional locations, which together allow 277. A 279-site universe would imply 91 available additions if the sets were disjoint and exhaustive. **Neither limit rules out the reported totals on counts alone.** For example, the largest selection of 238 requires at least 50 additions. This argument cannot establish geographic, budget or service feasibility.

The mass balance is useful. Model 1 gives 188 + 44 − 9 = 223. In the low case 188 + 38 − 58 = 168. The high case's 50 openings and total 238 imply no closures under the same accounting. Keep these [site comparisons](facilities.csv) distinct from the [two forecast scenario descriptions](scenarios.csv). Applying −20% and −33.4% separately to a baseline of 60,294 visits gives 48,235.2 and 40,155.804 conditional daily expectations. These mechanical scalings are not new forecasts. Different underlying populations, model runs or reference periods could explain different percentages.

### A decision that does change

At 223 sites and weight 0.50, Tables 2 and 3 give a 2.71 km median distance. One gives a 13.8-minute median journey and the other 31.2 minutes. The 17.4-minute difference puts them on opposite sides of the stated desirable 30 minutes. Table 4's 13.1 minutes belongs to the 225-site solution. It cannot decide between the two earlier figures. [Check table IDs and units](travel.csv). Require the routing basis, weights, travel matrix, candidate sites and scenario definitions. These summaries cannot identify forecasts by group, the time when outcomes were known or errors at comparable dates.

## Verification

Run `python3 -B audit.py` and `python3 -B -m unittest discover` in this directory, Python 3.10+ standard library. Use `--write` only with the first command to replace calculated tables. Check the [extraction notes](crosscheck.md) against the linked article tables before relying on the aggregate comparisons. The offline checks recompute differences and test explicit source exceptions. They cannot determine intent, publication status or the authors' actual input files. No proposed manuscript has been altered.
