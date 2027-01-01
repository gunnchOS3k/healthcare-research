# A04 and G14 • What can the totals tell us?

**Internal methods review.** Use A04 for a measurement question and G14 for vacancy costs. Do not attribute dollar savings to exhaustion or a retention initiative. The supplied cohorts and posts are unrelated fictional examples with different time periods and no common identifiers. Assess one combined educational exercise if neither candidate acquires independent evidence. Keep both IDs open.

## A04 • The sign is unidentified

The four unit and overtime groups contain 1,000 fictional employees with 65 voluntary departures in a 90-day period. There are 271 affirmative exhaustion responses and 225 missing answers. The source gives no joint count of people answering yes and leaving. Even knowing every survey answer would still leave the assignment of exits unknown.

Within a group of n employees with e exits and k affirmative answers after resolving missing responses, the number of exits among affirmative employees can be any integer from max(0, k + e − n) to min(k, e). For every possible k the code retains both extremes. It combines groups by their affirmative counts while preserving all observed margins. Compare exit fractions in the affirmative group and the complement, then multiply by 100 for percentage points.

| Feasible pooled example | Affirmative | Exits among affirmative | Difference |
|---|---:|---:|---:|
| Assign all missing as affirmative and all exits to the complement | 496 | 0 | −12.90 pp |
| Assign all missing as negative and all exits to affirmative staff | 271 | 65 | +23.99 pp |

Both extremes satisfy the four group totals. Giving equal weight to each group-specific contrast instead yields −14.72 to +23.36 points. [Bounds](results/bounds.csv) and [conditional counts](results/margins.csv) are logical limits. There is no estimated sampling probability. The question here is different from the original overtime-band contrast. One item cannot diagnose burnout. A temporal or causal interpretation would require an appropriately reviewed design and validated measurement, including how exposure precedes the outcome.

## G14 • Timing and shared relief

[Five measures in each of 64 existing scenarios](results/check.csv) matched the stored calendar, using a separate interval-count method. To see why the horizon matters, fix six weeks to hire, 40 internal relief hours each week, and 40 backfill hours upon hiring. Charge $16,000 at the outset. In the 15 possible pairs of voluntary openings assumed avoided, 11 cover that cost by week 52. Four more reach break-even or better by the final hire. These pairs are AH, DH, EH and GH. None covers a $24,000 charge. This is an exhaustive list under fixed inputs. No likelihood is assigned to preventing any opening.

For example, E and H give $12,200 in avoided expenditure by week 52. The remaining four weeks at $500 plus training of $1,800 bring savings to $16,000 at week 57. A and B expose a different issue. Adding each opening's savings in isolation overstates the joint saving by $1,400. Using the same premium relief hours twice would distort a funding decision. Review [all pairs](results/pairs.csv) and the [weekly trace](results/trace.csv). The difference measures modeled premiums and listed costs, omitting other operating effects, employee outcomes and discounting. Obtain real vacancy dates, overtime and agency payments, budget authority and a credible comparison design before decision use.

## Checks and limits

[Design](design.md) and [input fingerprints](inputs.sha256) predate this execution in local history. Run `python3 -B -m unittest discover -v` here for all six checks, including exhaustive cross-tabulations on small cases and a temporary rebuild. To inspect an alternate output use `python3 -B run.py /tmp/workforce-review-new` with an unused location. The proof files use relative paths from the continuation directory. Prior results were visible. The same tool implemented both checks. Human reconstruction, dataset access, literature, ethics and journal review remain outstanding. See the [management journal assessment](../policy_management/README.md).
