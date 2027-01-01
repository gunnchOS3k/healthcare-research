# G12 · How long can a lower-cost bid wait?

Private technical reading record · 1 January 2027 UTC · v1. [Learner case](learn.md) · [Separate answer key](answers.md) · [Frozen design](design.md) · [Route checks, public evidence and exclusions](sources.md).

**In 18 of the 216 existing DH-02 comparisons, waiting one day changes the lowest-cost eligible offer from A to B.** A’s privacy document is exactly at the 90-day limit. Any delay requires fresh evidence to retain A. B has 45 days left under the same rule. No existing document set can justify another contract term years later. These are fictional administrative decisions. No actual offer or renewal is verified.

## Two decisions use different clocks

The [original scorecard](../../transfers/results/DH-02.csv) combined price and scripted ease after screening [documentary evidence](../../transfers/DH-02/inputs/evidence.csv). The [later service comparison](../service_commitment/README.md) priced fallback and repeated setup and exit across ten years, assuming equivalent evidence at every renewal. This review tests the time left on the actual fictional file and what the first term alone could justify if equivalent proof does not return. The government sources already address reassessment and lifecycle costing. The two calculations below isolate the decision that needs additional evidence.

### 1. Is the choice still available when approval happens?

For each [historical ten-year decision](../service_commitment/results/DH-02.csv), freeze all terms and let the age of every filed proof rise together. A 90-day limit includes the 90th day. Missing proof or an inadequate commitment cannot be cured by waiting. Apply the historical annual fallback limit separately. The table groups the same 216 settings by current choice. It counts grid combinations without assigning probabilities.

| Proof limit | Day 0 | First later interval | First day with no eligible offer in any setting at that limit |
| --- | --- | --- | ---: |
| 30 days | 72 held | All remain held | 0 |
| 60 days | 60 B, 12 held | Days 1–15 unchanged | 16 |
| 90 days | 18 A, 42 B, 12 held | Days 1–45 give 60 B and 12 held | 46 |

[Proof lifetimes](results/proof.csv) identify the limiting field. [The 384 decision intervals](results/windows.csv) include loss of a second offer even if the winner stays unchanged. B’s support document is binding at 60 and 90 days. C lacks verified privacy evidence and D fails support and exit. At 1,000 annual tasks and capacity 40, A and B require 300 and 100 fallback slots respectively. The 12 holds under each of the 60- and 90-day limits follow from that breach.

### 2. How much extra cost can the first term absorb?

Restrict the price comparison to the 48 cases in which **both A and B are feasible today**. A has the shorter evidence lifetime. B leads in all 24 two-year settings and in six of the 24 five-year settings. For the remaining 18 five-year settings, price A for one term only and B thereafter, conditional on B requalifying at every subsequent boundary. Compare that partition of existing costs with B throughout. A delayed initial award and a failed future renewal are separate tests.

The [renewal calculations](results/renewal.csv) below hold the 90-day rule, 400 annual tasks and 300 fallback slots fixed. Differences are B minus A. All figures come from the fictional USD inputs. A positive ceiling refers only to **additional costs beyond the already paid exit and successor setup**. A dash indicates that starting with A already costs more.

| Years per term | Maintenance factor | Fallback price | Day 0 | Ten-year difference today | First-term difference today | Highest extra switch charge at first renewal |
| ---: | ---: | ---: | --- | ---: | ---: | ---: |
| 5 | 1 | $25 | A | $4,520.13 | $2,534.38 | $3,234.58 |
| 5 | 1.5 | $25 | A | $6,450.57 | $3,616.75 | $4,615.99 |
| 2 | 1 | $25 | B | −$31,018.77 | −$7,469.39 | — |
| 5 | 1 | $100 | B | −$41,810.28 | −$23,442.48 | — |

In the first row A throughout costs $125,611.73, B throughout $130,131.87 and A followed by B $127,597.49. At five years the conditional switch already includes A’s final operating payment and exit plus B’s setup. An extra $3,234.59 at that date would erase the first-term advantage. Any separate expense incurred today also consumes the same margin. For a term T and first-term advantage S, the combined expense R today and extra M at renewal must satisfy R + M / 1.05^T ≤ S. Do not add the two ceilings.

**Cents matter.** Round differences only after subtracting. The [historical memo](../../transfers/DH-02/memo.md) reports $11,193.34 for a five-year comparison without fallback, which follows from subtracting displayed costs of $68,633.78 and $57,440.44. The [underlying charges](../../transfers/DH-02/inputs/bids.csv) give $11,193.333857 before rounding, or $11,193.33. No original value was changed. In the table, monetary differences are rounded half up. Affordable whole-cent ceilings are rounded down.

## Reproduce and inspect

Run from this folder with standard Python 3.10 or later. The [local freeze time](frozen.txt) and [source hashes](inputs.sha256) cover the plan and existing records before this calculation. They do not constitute external registration.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit_g12.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
```

[Calculation code](audit_g12.py) · [Independent tests](test_g12.py) · [Saved checks](tests.txt). [Control replay](results/controls.csv) matches all 60 original decisions, 240 bid comparisons, 216 service decisions and 864 offer ledgers. Tests check all days 0–91 directly, compare independently discounted year-by-year bills for all 48 pairs, test the affordable cent and next cent, reject defective input structures, verify [published arithmetic](results/public.csv) and regenerate every CSV byte for byte.

The first six filters in windows and renewal are maximum age, years per term, maintenance factor, annual tasks, annual fallback capacity and fallback price. For windows add the inclusive start day. A blank end means an indefinite hold while documents remain unchanged. Costs remain measured at contract start. A blank proof deadline means the offer already fails. Negative signed advantages in renewal have no nonnegative ceiling. Compare the $25 and $100 rows at 90, 5, 1.0, 400 and 300. The published comparison uses five-year UK forecasts in pounds. It supplies no USD estimate, health effect or renewal charge.

## What remains open

This comparison assumes fixed prices at all renewals, full setup and exit at every boundary, the same task mix, no overlapping service or interruption and 5% annual discounting. The snapshot ages are hypothetical. No proof refresh is modeled. The mixed path requires new, valid successor evidence. Without that proof the appropriate state at renewal is unknown and a commitment must remain on hold. Obtain independent verification of bid terms, documented expiry and repair procedures, fallback feasibility, failure rates, renewal eligibility and separately chargeable transition work before judging a real decision. A05 addresses budget authority. This question concerns loss of eligibility under comparable service and replacement obligations. Evidence is insufficient for a publication or action.
