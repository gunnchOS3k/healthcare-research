# Can the annual pool overstate the value of scheduling software?

**HF-02 decision exercise.** Do not recommend the modeled offer on annual pooling alone. The same three-year offer can look attractive when hours are pooled across a year and fail to cover its costs when overtime savings expire each month. All contract terms and workload patterns are fictional. The calculation tests one financial assumption and gives no evidence that scheduling software produces these effects.

[Change the payroll calendar](chart.html) · [Guided reconstruction](learn.md) · [Separate key](answers.md) · [Design](design.md) · [Original terms](../../finance/HF-02/terms.json)

## One decision at a fixed workload

Use 80% uptake, a one-year launch delay, no downtime, 1,000 paid overtime hours per year and 55% conversion. All 495 placements of the four high months retain the same total payroll. The contract requires $18,000 at the start and $18,000 in gross year-one operating costs, exactly the operating limit. Spending authority and avoided cost remain separate.

| Expiry of payroll opportunities | Lowest net value | Highest net value | Positive calendars | Conversion for the hardest calendar to break even |
| --- | ---: | ---: | ---: | ---: |
| Annual | $10,191.34 | $10,191.34 | 495 | 47.01% |
| Quarter | −$2,735.99 | $10,191.34 | 405 | 59.29% |
| Month | −$7,045.10 | −$7,045.10 | 0 | 71.58% |

With four high months clustered from January through April, there are two low quarters. Spreading those months evenly across quarters restores the annual result. Monthly expiry removes the option to move savings between months. The first year has no release in this example. During each subsequent year the same 792 potentially convertible hours yield 792, 646 or about 597 hours of offsets depending on timing. The annual calculation may also credit pre-launch overtime when a rollout occurs midyear. Treat it as an optimistic upper limit.

## Other outcomes and limits

Among the original 144 terms and conversion settings, 21 have positive annual value. With quarterly expiry, 18 stay positive for every tested calendar and three depend on placement. With monthly expiry, 17 stay positive and the rest never reach a positive value at their specified conversion. The 250-hour annual ceiling cannot repay the offer even with full conversion. Positive counts are decisions under defined patterns. They do not estimate adoption rates or probabilities.

The [432 comparisons](results/comparisons.csv) contain extrema, a witness for each extreme, and the number of positive arrangements. [Exact thresholds](results/thresholds.csv) give conversion fractions before rounding. A zero net value is a break-even boundary. Only a strictly positive value is counted. [Calendar classes](results/classes.csv) group the 495 allocations by matching opportunities. The first listed calendar is a representative. No source record was added to the original 144 [control rows](results/controls.csv).

For a real feasibility study, check the offer term, work calendars, minimum paid blocks, cancellation deadlines, role eligibility, funded overtime actually removed, and whether a small service loses coverage. Coarse matching can still overstate savings. Earlier or later payments move present value. No facility has approved these assumptions. Do not double count the separate HF-01 analysis of role matching or claim a reduction in documentation burden for F02.

## Reproduction

From this directory verify `shasum -a 256 -c freeze.sha256`. Run `python3 -B calendar_cost.py replay` with a fresh destination, compare `diff -r results replay`, then run `python3 -B chart.py` and `python3 -B -m unittest -v`. The checks reconcile all historical annual outputs used for the decision, enumerate separate month-level cash ledgers for the three calendar-sensitive cases, check every reported class boundary and regenerate the tables. No separate human replication has been completed.
