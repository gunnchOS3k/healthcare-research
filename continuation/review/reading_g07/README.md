# G07 · Can the same budget protect six zones and a seasonal peak?

**Yes, under the primary fictional assumptions.** Protecting at least a third of maternal outreach requests in every priority zone and placing at least 70% of pediatric peak requests takes 72 of 96 assumed credits. Requiring a third only across all six zones takes 66. The lowest-travel pooled choice gives four zones no places.

The two programs have different requests, calendars and resources. The shared credit is an illustrative price assumption. No actual exchange rate, shared staff, patient outcomes, co-location, common funding or service recommendations are implied. This private exercise uses only the saved fictional [travel times](../../populations/SP-01/inputs/routes.csv) and [pediatric requests](../../populations/SP-02/inputs/schedule.csv). Read [the local design](design.md), [independent sources](sources.md) and [policy holds](routes.md).

## Read the decision at the office table

Keep a 45-minute one-way cap, up to 20 minutes of extra travel from the northern row, one or two sites, and a pediatric roster fixed before learning whether six physical places will close on days 51–60. Each outreach place and each extra staffed day costs one credit. A second site costs four additional credits. Baseline activities remain outside this incremental budget.

| Maternal promise | Sites and reserved places | Maternal credits | Pediatric credits | Total | Unused | Lowest zone share |
|---|---|---:|---:|---:|---:|---:|
| One third pooled | West 36 | 36 | 30 | 66 | 30 | 0 |
| One third in every zone | North 23, West 15 | 42 | 30 | 72 | 24 | 1/3 |

The [comparison file](results/comparison.csv) gives minimum feasible spending, with any uncommitted balance left unused. The pair is keyed by limit 45, delay 20, max_sites 2, unit_floor 1/3, require_closure 1 and peak_floor 7/10. Change only policy from pooled to each.

### Hand check · six zones

Of 274 maternal requests, 108 come from six zones without a recorded alternative. Keep those six in the denominator even if inaccessible. The other 166 remain outside this dedicated program. No evidence establishes that their alternatives can actually accommodate them.

| Zone | Requests | Pooled places | Protected places | Reserved site | Worst minutes at that site |
|---|---:|---:|---:|---|---:|
| A | 15 | 0 | 5 | North | 45 |
| B | 22 | 0 | 8 | North | 32 |
| C | 10 | 0 | 4 | North | 35 |
| E | 24 | 24 | 8 | West | 12 |
| H | 17 | 0 | 6 | North | 37 |
| I | 20 | 12 | 7 | West | 26 |

Round each zone's third upward. These six quotas require 38 slots instead of 36. A needs North and I needs West under the primary cap. The two extra slots and second-site charge account for all six additional credits. Unassigned priority requests fall from 72 to 70. Total assigned one-way minutes rise from 600 to 1,121, across different numbers and locations of requests. This is a distributional choice. Other pooled assignments can distribute slots differently.

**Where money stops helping.** From A the shortest route is 25 minutes before disruption. Twenty extra minutes meet the cap exactly. At 21 the shortest is 46, so even a larger budget cannot satisfy the zone floor under this cap. The pooled plan still qualifies by leaving A out. Allowing only one site also defeats the zone floor at delay 20. With a 60-minute cap, North alone can cover the quotas. The total falls to 68 credits while assigned travel rises to 1,527 minutes. These are administrative test limits, with no judgment about acceptable travel.

### Hand check · the seasonal roster

Peak days 41–80 contain 225 pediatric placement requests. Reaching 70% requires at least 158 placements. The office compares 195 rosters under each physical state. The two possible closures are never used to change an already chosen roster.

| Roster | Extra staffed days | Peak placed, ordinary | Peak placed, closure | Days 81–120 unplaced, closure |
|---|---:|---:|---:|---:|
| Original 12 staffed | 0 | 155 | 149 | 11 |
| Add 1 on days 44–53 | 10 | 159 | 151 | 11 |
| Add 3 on days 64–73 | 30 | 165 | 159 | 11 |

In the closure state no roster costing fewer than 30 staffed days places more than 156 peak requests. The last row places 159, leaving 66 unplaced at peak. Against baseline under closure, 14 previously missed requests gain a place while four previously placed requests lose one over the whole calendar. The net gain of ten masks those losses. Earlier admissions can occupy capacity needed later. The [calendars](results/calendars.csv) retain both counts.

A budget for only the ordinary state would spend 52 credits with the protected maternal plan. Making the same arrangement cover either closure state raises the minimum to 72. Raising the pediatric requirement to three quarters brings the protected total to 162 within this roster menu. At four fifths, none of the tested rosters reaches the target under closure. This does not rule out other patterns of staffing.

### Price boundary

For protected zones, 96 − 42 = 54 credits can pay for 30 staffed days. The highest affordable unit price is exactly **9/5**. For the pooled rule it is **2**. At price 2, the pooled choice costs exactly 96 and the zone guarantee costs 102. The six-credit shortfall comes solely from the imposed credit model. Never add the two programs' counts or call their sum people reached.

## What was verified

[The prior review](../population_capacity/README.md) priced neither program against the other. It tested one maternal site at a time, with a minimum over reachable zones, and compared several pediatric rosters with 60 extra staffed days. Here every priority zone must count under the protected rule. The larger roster menu varies both timing and cost. Geography and pediatric admissions interact only through the assumed credit ceiling. Separate minimization is exact because there is no other coupling. A shared workforce, site ceiling or fixed conversion restriction would require a different model.

| Evidence | Scope |
|---|---|
| [Historical replay](results/controls.csv) | 12 maternal and four pediatric original summaries. 144 previous outreach comparisons and 1,728 zone rows. 48 prior calendars and 5,952 daily records. |
| [Primary prices](results/comparison.csv) | 864 combinations of seven opening controls. Pooled and each apply only to the six maternal zones. |
| [Price stress](results/prices.csv) | 7,776 rows adding second-site setup and extra staffed-day price. Exact fractions. Margin is positive for a balance, negative for a shortfall. |
| [Seasonal records](results/calendars.csv) | 390 rows. A code such as plus3_10_64 means three extra places for ten days starting day 64. Earlier start codes retain three places for 20 days. |

Status **travel** or **roster** marks an infeasible requirement within its own menu. Both can fail. Missing costs in those rows are undefined. **Budget** means both are feasible separately but exceed the joint allowance. **Fits** includes equality. The 96-credit ceiling was chosen for illustration from 36 outreach places and 60 staffed days before extra setup. No price was measured.

Run from this directory with standard Python and the private tree available.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run_g07.py replay
diff -r results replay
shasum -a 256 -c audit.sha256
```

[Timestamp](frozen.txt) and [input hashes](inputs.sha256) record the exploratory local plan before calculations. No registration. The [program](run_g07.py) handles stays by their departure dates. [Independent tests](test_reading_g07.py) rebuild occupancy by marking each day of each stay, assign individual requests across all site subsets, check all paired costs and compare every generated file byte for byte. [Verification record](verification.txt).

**Remaining evidence.** A human review must validate the two service definitions, independent seasonal demand, alternate capacity, accessible travel and route variation, one-way limits, workforce and site feasibility, actual prices and community priorities. Check protected groups for loss outside the six-zone denominator. Resolve comparison rights, contributions and venue-specific rules. No publication status or operational recommendation follows from these calculations.
