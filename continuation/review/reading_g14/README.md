# G14 and A04 · When released hours still cost money

[Design](design.md) · [evidence and exclusions](sources.md) · [venue checks](routes.md) · [prior paired study](../retention_overlap/README.md) · [verification](checks.txt)

**Decision in this fictional example.** Before converting fewer vacancies into a projected saving, verify that both plans can cover every opening, then check which agency hours can actually be removed from the bill. With an 80-hour weekly agency ceiling, keeping two employees in their existing posts covers a $16,000 price under pay-as-used terms. A 40-hour weekly billing minimum turns the same comparison from +$4,600 to −$200. The schedule and the assumed number retained are unchanged.

## G14 · Follow the coverage ledger

Use B as the potential mover into A and D as the second retained employee. Hold hiring at six weeks, weekly internal relief at 40 hours, training per hire or transfer at 40 hours, and the accounting endpoint at week 52. [Filter the main case](results/main.csv) to cap 80. All amounts below are net of the $16,000 program price. The reference plan incurs no program charge.

| Policy | Agency hours used | Net with no minimum | Last sufficient weekly minimum | Net at 40 minimum |
|---|---:|---:|---:|---:|
| Stay in both posts | 80 | +$4,600 | 38 h | −$200 |
| Move B into A, reuse hiring process | 80 | +$2,800 | 23 h | −$2,000 |
| Move B into A, restart recruitment | 160 | −$2,800 | None | −$5,200 |

**Hand check.** The [earlier weekly ledger](../retention_overlap/results/calendar.csv) shows 320 reference agency hours, including two weeks with 80 hours and four with 40. The stay plan has two weeks with 40. A 40-hour minimum requires payment for 2,160 hours under reference and 2,080 under stay. The paid difference is 80 hours although usage falls by 240. The surplus falls by 160 × $30 = $4,800. Up to a 40-hour floor, each additional guaranteed hour reduces the stay surplus by four idle weeks × $30. At 38 hours it is +$40 and at 39 it is −$80. Training fees and recruitment are already included.

**Check the ceiling separately.** A 40-hour weekly maximum leaves the reference short by 40 hours in each of weeks six and seven. The three program plans cover demand. The financial comparison is blank because treating unavailable coverage as free would value unlike service. Resolving this requires a verified source and price for additional coverage or a separate assessment of the service consequences.

[Selected floors](results/terms.csv) · [All thresholds](results/thresholds.csv). At an 80-hour ceiling all 504 year-one comparisons cover their own demand. Of these, 217 cover the program price with no minimum, 174 at 20 hours, 106 at 40 and 53 at 80. At the 40-hour ceiling only 252 are service-comparable. Across 51,156 eligible pairs of policies and minimums, no threshold regains sufficiency after a shortfall. These repeated settings have no probability weights. A blank first shortfall in a feasible row means every tested minimum suffices. A blank last sufficient value means none does. Excluded rows show zero tests. Each minimum is an assumed payment obligation with no rollover. The model omits other contracts, pay differences, productivity, satisfaction, charge timing and actual vacancies.

## A04 · Exposure and the exit boundary

The [fictional workforce](../../../projects/HW-01/cohorts.csv) records voluntary departures over 90 days. The organization boundary and individual days at risk remain unknown. Give all 935 survivors the full period and each leaver from one to 90 days. [Per 1,000 staff-days](results/exposure.csv), the higher-minus-lower overtime contrast stays positive when pooled (+0.258 to +0.361) and negative after giving both units equal weight (−0.181 to −0.057). In North, the least negative contrast gives every high-band exit just one day and every low-band exit 90 days. Then 36 exits over 32,796 days versus 10 over 9,000 give −0.0134 per 1,000 days. The sign reversal across populations survives these timing extremes. Internal moves, partial follow-up, job definitions and survey linkage are separate uncertainties.

## What can be defended?

- The [Muir lead](sources.md) already models turnover and costs. Its printed cost per employed year differs by $5,144. [Using the displayed totals and durations](results/decomposition.csv) gives $5,144.30. Averaging both orders of changing the inputs assigns $2,708.90 to total cost and $2,435.40 to differing employment time. Both are arithmetic terms. A staffed-year ratio cannot substitute for a budget saving. [Rounding checks](results/lead_rates.csv) reconcile annual costs under ordinary precision bounds. The printed time shares of 51% and 30% fall below the ranges from a simple ratio of displayed durations. Verify definitions and final tables before interpreting this difference.
- **Keep one paired evidence record pending human review.** Both IDs share HW-01 and HW-03. A04 concerns exit definitions and exposure. G14 concerns comparable service and avoidable payments even at the same assumed retention. These tests reuse prior data. The [HW-04 staffing](../../labs/HW-04/comparison.csv), [HF-01 finance](../../labs/HF-01/comparison.csv) and [GH-05 definition](../../labs/GH-05/comparison.csv) exercises supply no common employees, rates or contracts. None identifies departures caused by burnout or proves an intervention works.
- Before advancing, verify definitions of employer and job, entry and exit dates, opportunity for follow-up and validated measures. Separately obtain authorized evidence for actual coverage, vacant hours, fill dates, prices and enforceable minimums. Confirm whether a distinct managerial decision remains after prior publication, overlap and access review. No employment, clinical or procurement recommendation.

## Reconstruct locally

Use standard Python 3 from this directory, substituting an unused folder for `fresh`.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py fresh
diff -r results fresh
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

The source freeze predates the new calculations. A separate event sweep matches all 20,784 earlier weekly rows and 1,008 policy outcomes, including the later hiring horizons. Tests reconstruct payments from post IDs, verify every threshold, check exposure corners, published denominators and exact file regeneration. These technical checks leave human review open.
