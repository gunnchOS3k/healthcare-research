# B05 • Where does a fixed allocation fall short?

Private decision evidence • 1 January 2027 UTC. AI-assisted exploratory simulation. All four services, reports and demand paths are fictional. No changes to the original [AI-01 exercise](../../../projects/AI-01/README.md), the [earlier forward tests](../../extensions/tech/README.md) or any manuscript.

**Decision finding.** In the prespecified temporary shift with delayed reporting, a three-match forecast reduced the mean 84-day shortage attributable to ticket placement by 33.375 units compared with the four-weekday mean. Every one of the 32 paired paths also put more shortage in the two smaller services under the three-match rule. The simpler frozen schedule had the lowest aggregate placement loss of the five rules in this setting. It left the smaller services with more shortage than either of the two main comparators. A decision owner needs to say how much to value that difference before selecting a policy.

## Why a new test was needed

The original [memo](../../../projects/AI-01/memo.md) compares absolute forecast errors with sums of positive forecast errors. Forecast totals varied. The [prior extension](../../extensions/tech/design.md) added 56-day disruptions while keeping the forecast-based outcome. The [B05 assessment](../dossiers/B05.md) called for a comparison that allocates the same resources and identifies where the shortfall appears. This test uses fully assigned daily integer budgets. It keeps a delay in the reporting feed distinct from the underlying demand. The eligibility and alert interventions studied elsewhere are outside this comparison.

[Design and decision rules](design.md) and [historical file digests](design.sha256) preceded creation of the new paths. All original results were already available. The paths are synthetic continuations of one 175-day teaching calendar. They cannot serve as independently observed test data.

* Every policy receives the same daily tickets for a given budget setting. Freeze a schedule from eight matching weekdays ending before the last seven days of the original calendar. Forecast the next day from the preceding 63 days only. For each rule, divide the budget in proportion to forecasts, round down and distribute leftover units by largest remainder. Rotate the first area for exact ties.
* For the primary test, move six daily demand units from Central to Meadow and four from Market to Harbor on days 29–56. System demand is unchanged. For the preceding seven historical days, Meadow and Harbor report three quarters of their final counts rounded down. Older observations become final. The comparison arm with immediately final histories quantifies the difference a faster feed would make under these assumptions.
* Shortage is positive realized demand above allocated tickets, summed over areas. With a shared pool, at least the positive part of total demand minus budget is unavoidable. Subtract this pooled amount each day. The remainder is called **avoidable placement loss** here. It equals the smaller of total idle tickets and total shortage. A fully informed allocator could reassign that many tickets before demand occurs. Such foresight and perfect transferability are hypothetical.
* The unit for comparisons is an entire 84-day trajectory. Each seed supplies two paths with the same daily totals. All policies see the same path in a comparison. The results describe 32 paired simulations. The scenario range estimates no real-world confidence level.

## Main result

Shift, lagged low-volume feed, 100% budget. Over 32 paths the simulated demand totaled 336,042 units and the ticket supply 336,000. Daily constraints yielded 7,282 unavoidable shortage units even though the aggregate difference was only 42. Surplus tickets cannot be carried between days.

| Allocation weights | Forecast MAE per area-day | Avoidable units per 84 days | Low-volume shortage / 41,270 | High-volume shortage / 294,772 | Explanation points |
| --- | ---: | ---: | ---: | ---: | ---: |
| Frozen eight weekdays | 3.418 | 351.500 | 11,571 (28.04%) | 6,959 (2.36%) | 1 |
| Prior week | 4.164 | 440.844 | 13,654 (33.08%) | 7,735 (2.62%) | 0 |
| Recent seven days | 5.338 | 403.906 | 12,977 (31.44%) | 7,230 (2.45%) | 1 |
| Four weekdays | 3.796 | 394.625 | 9,286 (22.50%) | 10,624 (3.60%) | 1 |
| Three matches | 3.618 | 361.250 | 10,408 (25.22%) | 8,434 (2.86%) | 3 |

The subgroup columns count raw shortages across all 32 paths. They include both unavoidable and avoidable components. No unique allocation of unavoidable loss to groups is assumed. Explanation points apply the earlier rubric, one each for multiple reference targets, adaptive ranking and a distance tie rule. The shared ticket allocation step is common to every method. No human understanding was measured.

Three matches minus four weekdays gave an average placement difference of −33.375, ranging from −55 to +4. Thirty-one paths had less placement loss and one had more. In the low-volume group raw shortages rose by 35.0625 on average, ranging from +16 to +54. In the high-volume group they fell by 68.4375 on average, ranging from −90 to −39. The group differences sum to the overall difference because the daily budgets and actual totals match. Low-volume assignments fell by 3,827 tickets across paths. Their raw shortages rose by 1,122 units, since assignments and shortages have different accounting when some tickets go unused.

| Area | Demand across paths | Four weekdays shortage | Three matches shortage | Change |
| --- | ---: | ---: | ---: | ---: |
| Meadow | 16,481 | 4,686 | 5,285 | +599 |
| Harbor | 24,789 | 4,600 | 5,123 | +523 |
| Central | 166,403 | 6,487 | 4,906 | −1,581 |
| Market | 128,369 | 4,137 | 3,528 | −609 |

**Illustrative preference calculation after the run.** Suppose each unit of low-volume shortage receives weight w and each high-volume unit weight one. For the two main policies the total weighted difference is 1,122w − 2,190. The sign changes near w = 1.952. At w = 2, the three-match rule incurs 54 more weighted units. This simple break-even comparison specifies no acceptable weight, does not compare all five actions and has no equity or clinical validation.

## When the ranking changes

Each row reports three matches minus four weekdays in avoidable units per paired path. Negative values favor three matches. These are designed stresses with no probability weights.

| Path and feed | Budget | Days | Mean difference | Paths with less / equal / more |
| --- | ---: | --- | ---: | ---: |
| Shift, seven days provisional | 100% | 1–28 | −3.031 | 20 / 1 / 11 |
| Shift, seven days provisional | 100% | 29–56 | +14.906 | 1 / 0 / 31 |
| Shift, seven days provisional | 100% | 57–84 | −45.250 | 32 / 0 / 0 |
| Shift, seven days provisional | 90% | 1–84 | −56.688 | 32 / 0 / 0 |
| Shift, seven days provisional | 110% | 1–84 | −2.250 | 19 / 1 / 12 |
| Shift, immediately final | 100% | 1–84 | −46.688 | 32 / 0 / 0 |
| Stable, seven days provisional | 100% | 1–84 | +5.969 | 11 / 0 / 21 |

The main advantage arises after the shift ends. During the shift itself the four-weekday rule usually incurs less placement loss. Removing the shift reverses the full-period comparison at the primary budget. Using retrospectively final counts in place of the provisional data would overstate the three-match advantage by 13.3125 units on average in the shift setting. It would also change the lowest-loss method among the five from frozen to the recent seven-day mean. That mean gives 322.4375 avoidable units with immediate finalization and 403.90625 under the delayed feed. This timing comparison measures sensitivity to one constructed reporting process. No actual reporting delays were observed.

## Reproduce from the retained files

Run these checks from the current folder with Python 3.10+ and its standard library. Default commands read local files and write only to the terminal.

```sh
shasum -a 256 -c design.sha256
shasum -a 256 -c audit.sha256
python3 -B reconcile.py
python3 -B run.py
python3 -B independent.py
python3 -B -m unittest discover -v
```

Use `python3 -B run.py --new repeat` to generate a new local result directory once. No pre-existing directory can be overwritten. Keep the historical files in their relative locations. Resolve any checksum discrepancy before continuing. The [verification record](verification.txt) gives the checked environment.

* [Earlier results check](reconcile.py) reconstructs 1,792 original predictions including lags, 28 original summary rows and 196 original or extended score settings. The earlier study code is never imported or run.
* [Forecast and allocation logic](model.py) and [experiment](run.py) build [paired demand paths](tables/paths.csv), [seed-level results](tables/seeds.csv), [policy totals](tables/totals.csv), [group denominators and losses](tables/group_scores.csv), [paired differences](tables/pairs.csv) and [one path's complete primary ledger](tables/example.csv). The paths table stores stable counts. Add the transfer columns to Meadow and Harbor and subtract them from Central and Market for the shifted version. The blocks and all-days rows overlap. So do all, low, high and individual-area rows. Never sum overlapping summaries.
* [Separate replay](independent.py) reads the historical file and the retained paired path table directly, dates every finalization, constructs exact fractional forecasts, apportions tickets by residuals and computes losses through service counts. It checks all 160 primary method-by-path summaries from 13,440 method-days. It relies on the retained path values. The [tests](test_holdout.py) also check generation, history boundaries, corruption, ties, revision timing, budget conservation and the lower bound against all assignments over 1,792 small demand-budget combinations. Both implementations are AI-assisted. Independent human verification remains pending.
* [Worked exercise and oral defense](exercise.md) supports manual reconstruction of one daily decision.

## Evidence still needed

1. An operations owner must define the actual decision unit, staffing flexibility, costs, minimum coverage, carryover, substitution constraints, and the relative consequence of shortages in each area. These assumptions can reverse the ranking.
2. The stable generator uses the same frozen levels as one comparator. It gives that schedule a structural advantage. The temporary shift, bounded noise and systematic low-volume undercount are explicit stress assumptions. Independent prospective or timestamped historical demand, reporting vintages, budget histories and real workflow constraints would be needed for external validation. No patient records, outcomes, identities or protected attributes were used.
3. A separate human analyst should reproduce a path, audit timestamp availability and validate the metric and explanation rubric. Prespecify a genuinely independent period and uncertainty analysis before empirical work. A staff comprehension study would require a separate design, human review and authorization. No individual fairness, denied-care or clinical benefit claim is supported.
4. The [B05 dossier](../dossiers/B05.md) still requires prior-art review, separation from B04, public-version checks and publisher-specific AI and authorship review. This private evidence addendum makes no manuscript edits, approvals, outreach or dissemination.
