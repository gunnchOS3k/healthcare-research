# SC-01 · Would you promise 98% fill?

[Reorder chart](index.html) · [Seven stages](learn.md) · [Independent kit](practice.zip) · [Answer key](answers.md) · [Design](design.md) · [Source checks and restrictions](sources.md)

**Decision for this exercise.** Keep the pooled unit target and report the share of 60-day seasons reaching it separately. If the fictional committee also needs credible evidence of nine-in-ten season reliability under every tested delay pattern, defer the purchase recommendation. None of the selection rules clears that test across all six patterns. Do not use this exercise to set a real purchasing policy.

## Why the denominator matters

Consider a $12,000 ceiling, 40-unit lot, 98% target, independent suppliers and no persistence. Rank policies by holding charge, after screening for service. On the [512 selection seasons](results/grid.csv), splitting at 90 units passed the pooled check, but reached 98% in only 434 seasons. Adding the season requirement selected a split at 110 units with 465 successful seasons. We locked the [choices](results/selection.csv) before running new inputs.

| Performance on 1,024 new seasons | Split at 90 | Split at 110 |
|---|---:|---:|
| Unfilled out of 1,229,033 units | 11,919 | 7,914 |
| Pooled fill | 99.03% | 99.36% |
| Seasons reaching 98% | 849 | 904 |
| Pass rate | 82.91% | 88.28% |
| Fifth percentile of season fill | 96.26% | 96.52% |
| Lower confidence limit on pass rate | 79.60% | 85.39% |
| Mean days with unmet demand | 1.17 | 0.60 |
| Mean days a purchase was blocked | 1.95 | 3.01 |
| Mean committed purchases | $11,742.77 | $11,756.72 |
| Mean holding charges | $121.12 | $163.60 |
| Mean closing stock / units still due | 20.75 / 9.02 | 22.66 / 4.53 |

The stricter choice rescued 57 seasons and lost two. The net change was **+5.37 percentage points** with paired simulation standard error 0.73 points. It cost $42.48 more in mean holding charges and $13.95 more in commitments per season, calculated before rounding. Even so, 904 fell short of the 922 successes needed for the observed 90% threshold. The two stocks are end-of-horizon quantities. Outstanding deliveries already count against the cap.

## How the decision changes

Every row uses the same lot, cap and target. Copying links the two suppliers on a fresh day. Persistence carries both delay labels to the next day. Entries give the source, trigger in units, pooled fill and number of successful seasons out of 1,024. The dash means no policy passed the stricter selection screen.

| Copy | Persist | Pooled screen | Both screens |
|---:|---:|---|---|
| 0% | 0% | Split 90 · 99.03% · 849 | Split 110 · 99.36% · 904 |
| 0% | 75% | Split 90 · 98.46% · 698 | — |
| 50% | 0% | Split 90 · 98.32% · 651 | Single 110 · 99.56% · 972 |
| 50% | 75% | Split 110 · 98.76% · 782 | — |
| 100% | 0% | Single 90 · 97.78% · 522 | Single 110 · 99.56% · 972 |
| 100% | 75% | Split 110 · 98.35% · 672 | — |

The last single-source entries with 972 passes have the same A deliveries on every path. They are one repeated calculation. Their one-sided lower limit was 92.83%. At 100% copying without persistence, the pooled choice itself missed 98% on fresh data. Keep that failure visible. Picking a replacement from the new results would compromise this test.

The [fresh scores](results/scores.csv) are conditional on the selected rules and simulated input model. Exact lower limits use a one-sided tail of 0.05/12 in this planned family, including slots without a selection. A limit below 90% alone cannot establish a true shortfall. Other limits are exploratory, unadjusted for searching across many settings. The pooled ratios have no confidence guarantee. Held constant here is a cap, and actual spending differs. The [earlier fixed-order experiment](../supply_joint/design.md) addresses a different comparison.

## Reproduction and file guide

From this directory run `python3 -B -m unittest discover -v` without optimization. It checks the [frozen inputs](inputs.sha256), original 6,000 trials, 240 daily rows, 60 summary rows and 18 choices and regenerates all six tables. It also checks a second stock calculation using cumulative deficits and separately regenerated primary calendars. The fixed [selection manifest](choices.sha256) protects the scoring boundary. Local private history records the design at ab8f1691 and the selections at b32916ed. This is a retrospective supplement, with no prospective registration or independent investigator reproduction.

- [Historical panel](results/historical.csv) uses the original generator and lot, with no held-out sample. Open Original 100 seasons in the chart to compare the original two objectives.
- The grid has 540 policy summaries. Of 162 screens, 52 had neither choice, 55 had only the pooled choice and 55 had both. The fresh file has 165 scores. [Paired differences](results/contrasts.csv) give stricter minus pooled results for those 55 comparisons, including unchanged choices. Reusing seasons across policies avoids confounding the comparison with different draws.
- In grid and scores, units and unfilled are totals. Pass columns count seasons. Fill, p05 and fields ending in pct are percentages. Other outcomes are per-season means, with costs in dollars. The three ok flags distinguish meeting the pooled target, observing at least 90% successes and clearing the confidence threshold. The family field gives the divisor used for the one-sided tail.
- [Primary rows](results/primary.csv) contain nine groups of 1,024, indexed by copy, persistence, rule and one-based season. Holding here is in cents, purchases in dollars. Attained is 1 for a passing season. Match seasons within an environment before differencing. The 9,216 records reuse inputs.
- To write fresh copies in new, empty locations use `python3 -B model.py select my-selection` and `python3 -B holdout.py my-scores`. The second reads the locked choices under results. Compare both sets with the archived files. Run `python3 -B render.py` to check the static page. The optional [Chrome test](browser.cjs) uses Node, Playwright and local Chrome on this Mac.

Before extending to a real item, obtain permission and de-identified order, receipt, price, substitution and demand histories. Document censoring when demand goes unobserved during stockouts. Test day and order dependence separately, investigate partial receipts and carryover and agree on a service definition and shortage consequences with human owners. No patient outcomes, real supplier performance or economic benefits were measured.
