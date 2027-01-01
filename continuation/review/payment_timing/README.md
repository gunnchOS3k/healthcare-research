# G04 • A positive month end can conceal an earlier shortfall

Private fictional administrative exercise • 1 January 2027 UTC • AI-assisted, pending independent human review. Every amount, timing rule and processing slot is invented. No real payment decision, borrowing estimate or account is involved.

**The same 24 month-end balances can hide very different days.** With a two-month lag and 30,000 opening units, every month closed at or above 3,496.20. When all twelve ordinary receipts cleared on day 28, the ledger nevertheless had 120 negative daily closes. The first occurred on month 3 day 10, and the lowest was −9,703.80 on month 4 day 25. Moving those same receipts to day 5 removed all negative days. Both calendars ended at 40,131.20 and earned 10,131.20.

## What changed in this exercise

The [original VC-01 study](../../../projects/VC-01/README.md) tracked monthly accruals and collections. The [prior extension](../../extensions/people/README.md) varied collection losses, utilization and signed settlements through month 24. This [frozen extension](design.md) compares the order of events **within the same month**. The intermediate two-month lag is an added stress between the old one- and three-month controls. All twelve service months use the [existing fictional inputs](../../../projects/VC-01/months.csv). The [historical check](controls.py) reproduced the 28 original scenarios, 448 ledger entries, 162 prior extension rows and their practice copy.

Costs remain 6,000 plus 75 per visit. Half is paid on day 10 and the remainder on day 25. The linked payment remains 14 per member with a 4% increase for a process score at least 90 and a 4% decrease otherwise. A 50% share of the difference between 10 per member-month and outside spending yields a positive 3,000 settlement in the primary case. It clears on month 16 day 28. Outside spending influences that settlement only. The visit comparator keeps the original fee of 140 per visit and one-month lag.

Each service month's ordinary receipt is one batch. A priority slot moves that batch from day 28 to day 5 of the scheduled collection month. It does not change the amount, scheduled month, earned margin or month-end cash. The model assumes full collection and net settlement of any simultaneous transfers. No provider expense occurs after the twelfth service month. Twelve additional months allow runoff. Every month has 30 days. Negative balances remain visible as hypothetical unmet cash requirements while the simulation continues.

## Which batches matter?

Every subset of the twelve batches is evaluated at each of 36 linked timing and spending settings. There are 147,456 evaluated calendar choices including repeated timing patterns across settings. The unit is one alternative schedule for one fixed service year. The counts have no probabilistic interpretation.

The table reports the **additional opening amount** that would bring the lowest daily close to zero, beyond the original 30,000. It is a mechanical offset calculated after observing the full fictional path. The ranking minimizes that offset, then the sum of negative daily balance magnitudes, then the sorted IDs of earlier batches. The chronological comparator advances batches 1 through k.

| Early slots k | Subsets | Subsets with no negative close | Best offset | First k offset | Worst offset |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 0 | 9,703.80 | 9,703.80 | 9,703.80 |
| 1 | 12 | 0 | 9,675.00 | 9,703.80 | 9,703.80 |
| 6 | 924 | 0 | 5,693.80 | 5,693.80 | 9,703.80 |
| 9 | 220 | 0 | 3,894.40 | 3,894.40 | 9,703.80 |
| 10 | 66 | 1 | 0.00 | 0.00 | 9,703.80 |
| 11 | 12 | 2 | 0.00 | 0.00 | 9,703.80 |
| 12 | 1 | 1 | 0.00 | 0.00 | 0.00 |

The primary model requires **ten** early batches to remove every negative close. Only the set 1–10 works at that limit. They arrive in months 3–12, when service costs are still being paid. Moving batches 11 or 12 changes runoff dates after the last modeled service expense. If there is only one priority slot, batch 2 reduces the worst deficit by 28.80. Advancing batch 1 postpones the first deficit but leaves the worst one intact. The [worked lesson](exercise.md) shows why.

### Sensitivity to dates and signed amounts

| Ordinary lag | Lowest month end | Lowest day with all late | Negative days with all late | Lowest day with all early | Negative days with all early |
| --- | ---: | ---: | ---: | ---: | ---: |
| Linked, 1 month | 17,250.00 | 3,496.20 | 0 | 17,250.00 | 0 |
| Linked, 2 months | 3,496.20 | −9,703.80 | 120 | 3,496.20 | 0 |
| Linked, 3 months | −9,703.80 | −23,578.80 | 318 | −9,703.80 | 190 |
| Visit, 1 month | 16,225.00 | 2,900.00 | 0 | 16,225.00 | 0 |

These extrema and counts persist across all six settlement dates and both outside-spending scales tested for each linked lag. At the three-month lag the first deficit occurs before any ordinary receipt arrives. No within-month rearrangement can eliminate it. The visit plan earns 6,000 and ends at 36,000. It is a separate control with different economic terms.

At 120% outside spending the settlement is a repayment of 8,400 and margin falls to −1,268.80. Compare dates **within** a fixed spending scale. Earlier settlement has little effect on some outcomes because it follows the early trough. Its effect on accumulated deficits is visible in the three-month all-late case.

| Settlement in month 13 | Sum of negative daily amounts if day 5 | Same measure if day 28 | Day 5 minus day 28 |
| --- | ---: | ---: | ---: |
| +3,000 receipt | 3,491,854.50 | 3,560,854.50 | −69,000.00 |
| −8,400 repayment | 3,754,054.50 | 3,560,854.50 | +193,200.00 |

Month 13 opens at −3,894.40 in this case. Either settlement on day 5 still leaves the balance below zero until the ordinary payment on day 28. Moving the settlement changes its effect for exactly 23 daily closes. The difference equals 23 times the signed amount with the sign reversed. Neither the earlier trough nor the 318 negative days changes. Moving the settlement between months 16 and 24 also leaves the trough unchanged. The cumulative measure has units of amount times days. It is not a fee or interest expense.

## Offline replay

Use Python 3.10+ with standard library only. Run in this directory. The default commands leave stored files untouched.

```sh
shasum -a 256 -c design.sha256
shasum -a 256 -c audit.sha256
python3 -B controls.py
python3 -B timing.py
python3 -B daily_check.py
python3 -B -m unittest discover -v
```

For a separate reconstruction use `python3 -B timing.py --new repeat` once. The directory must be new. Preserve the relative historical paths in [design.sha256](design.sha256). Investigate changed bytes before proceeding. [Run record](verification.txt) lists the local checks.

* [Extremes](tables/extremes.csv) compares all-late and all-early. An empty earliest-negative field indicates no negative close. Blank minimum k means no clearing policy for a linked case, or no subset search for the separate visit comparator.
* [Conditional choices](tables/frontier.csv) contains every k for every linked setting. IDs are service months. [Primary calendars](tables/primary.csv) retains all 4,096 choices, the earliest deficit, first low day, offset, negative days, negative amount-days and negative days inside nonnegative-ending months.
* [Monthly closes](tables/month_ends.csv) are checked against every calendar within each setting. [Primary event ledger](tables/trace.csv) gives all-late, the minimum-slot clearing plan and all-early. Each row runs from start_day through through_day inclusive. Net flow occurs on its first day. Balances remain constant within the row.
* [Main implementation](timing.py) precomputes two event sequences per month. The identical monthly totals permit reusing each month's initial balance. A [separate daily implementation](daily_check.py) uses the original twelve records, rebuilds all 720 days for each primary subset and checks the stored summaries, every monthly close and all 13 primary choice rows. It evaluates 2,949,120 daily balances. [Nine tests](test_timing.py) include same-date netting, zero, odd cents, fixed margins, a one-cent failure witness, tie rules and table reproduction.

## Review needs

The processing opportunity, dates, repeated 30-day months and split expenses have no empirical calibration. The exhaustive benchmark sees all future events. It omits real processing effort, collections uncertainty, intraday ordering, contractual restrictions, ongoing service after month 12 and responses to a shortfall. Extending service would change which late receipts matter. The historical input, price assumptions and process metric need independent human review. A separate analyst would need dated authorized records and a prespecified operational comparison to assess external validity. The [G04 literature, overlap and publisher holds](../dossiers/G04.md) remain open. No manuscript writing, claims of human verification, clinical conclusions or external activity.
