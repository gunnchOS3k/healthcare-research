# A03 • Which weekly appointments can stay on the calendar?

**A fixed weekly menu of five slots in A, two in B and one in C survives every tested absence pattern when relief is placed in advance for uncertainty.** Keeping the same menu and paid hours but planning for specific loss dates passes only 220 of 286 timings. This is a private arithmetic check on two fictional teaching files. It supplies no real service recommendation.

[Venue holds](routes.md) · [Source checks](sources.md) · [Pre-run rules](design.md) · [Decision table](results/decisions.csv) · [Learner case](learn.md) · [Answer key](answers.md)

## The decision

Assume one workforce. Keep 1,206 hours of mandatory coverage, eight weekly teaching hours and all 64 released four-hour research blocks. Allocate 260 relief hours at 45 fictional dollars per hour. Commit weekly district slots and relief before absences become known. A loss removes eight hours in each of three weeks. The 286 alternative sets of weeks have no assigned probabilities.

The [district file](../../planning/HF-05/inputs/districts.csv) lists 8, 6 and 5 available slots. Require each district to receive at least fraction q of its listed slots every week, rounded up. A floor of 1/8 recovers the earlier one-per-district promise. At 1/5 the required counts become 2, 2 and 1. Capacity share is a sensitivity measure. It cannot establish geographic need, travel access or who is underserved. Each week's additional services have a 16-hour ceiling, a separate 1,400-dollar limit and a one-hour setup whenever C operates.

The [quarter file](../../researchoffice/RA-03/inputs/quarter.csv) supplies the original weekly hours and releases. Research follows the observed queue. It cannot precede release or extend past week 13. A flat schedule pays 20 hours of relief each week. A pooled schedule commits the same total in four-hour increments, with at most 28 in a week. Those are the [earlier office limits](../office_limits/design.md).

| Teaching hours per week | Minimum q | Relief placement | Weekly A, B, C | Quarter slots | Weekly district spend |
|---:|---:|---|---|---:|---:|
| 8 | 1/8 | Flat | 1, 1, 1 | 39 | $450 |
| 8 | 1/8 | Pooled | 7, 1, 1 | 117 | $1,050 |
| 8 | 1/5 | Flat | Infeasible | — | — |
| 8 | 1/5 | Pooled | 5, 2, 1 | 104 | $1,050 |
| 8 | 1/4 | Pooled | 3, 2, 2 | 91 | $1,000 |
| 0 | 1/5 | Pooled | 7, 2, 2 | 143 | $1,400 |
| 16 | 1/5 | Pooled | Infeasible | — | — |

All rows require the same plan to fit every timing. At eight teaching hours, increasing the pooled minimum from 1/8 to 1/5 loses 13 quarterly slots with no change in weekly spend. Moving from zero to eight teaching hours at 1/5 sacrifices 39 slots. These are conditional differences under separate spending ceilings. No money is transferred between budgets.

## Why the earlier answer changes

[Historical checks](results/controls.csv) match 378 vectors, 48 HF-05 choices and 66 breakpoints. They also check 1,152 prior feasibility decisions and 3,744 ledger rows. Only the highlighted prior optimum is independently reoptimized here. The [earlier model](../protected_service/README.md) varies district slots by week and knows the three losses in advance. With one slot per district protected, eight teaching hours and flat relief, it offers 126 slots, falling to five in its shortest week. Requiring a recurring menu under those same dates yields 65 slots. Protecting it against every timing leaves 39. The single loss combination 11, 12, 13 breaks the 65-slot plan by two research blocks at close.

**The timing comparison holds both prices and slots fixed.** With q = 1/5 and pooled relief, both following plans offer 104 slots. Each costs $11,700 for relief plus $13,650 in district spending.

| Planning assumption | Committed relief hours from week 1 through 13 | Timings completed |
|---|---|---:|
| Losses in 4, 8 and 12 | 8 8 4 24 4 16 28 28 28 28 28 28 28 | 220 / 286 |
| Any three loss weeks | 8 8 12 24 4 8 28 28 28 28 28 28 28 | 286 / 286 |

This particular fixed-date witness moves eight hours from week 6 to week 3 to become the second plan. All 66 failures include week 3. Several schedules can tie on slots. Planning for the fixed dates permits the second schedule too. **No slots need be sacrificed to cover all timings here.** It is the first schedule's vulnerability, not an inevitable failure of every fixed-date optimum.

## The weighted score misses a feasible choice

At eight teaching hours with pooled relief under any three losses, the 1/5 decision supplies eight weekly slots. Maximizing slots plus λ times the achieved minimum share would need λ at least 30 to beat or tie nine slots at 1/6 and at most 7.5 to beat or tie seven slots at 1/3. No shared value exists. A hard minimum therefore changes which efficient menu can be chosen, even if ties are accepted. This claim applies to this particular linear score.

[408 decisions](results/decisions.csv) use teaching hours, timing, relief style and requested floor as keys. The actual share may exceed the requested floor. The bounds column uses "open" for no finite upper bound. [408 hour tests](results/limits.csv) separate a failed weekly ceiling from insufficient academic time. Status names are explained in the [key](answers.md). [Timing audit](results/timings.csv) checks the fixed-date plans at eight teaching hours. [Weekly examples](results/weeks.csv) use the original dates for both loss plans and zero losses for the attendance control.

## Recheck privately

From this folder with standard Python and an unused output name, run

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest discover -v
python3 -B check.py fresh
diff -r results fresh
```

[Tests](checks.txt) check every service-hour boundary with an alternative schedule and forward queue, every decision by direct score crossings, the final three-week limit, earlier arithmetic and exact rebuild. Neither mathematical feasibility nor passing tests establishes real availability. The plan can accumulate a substantial research queue before quarter close. Review intermediate deadlines, staff continuity, cancellation rules, observed access, demand, applicable oversight and any duplicate claims with G11, G13 and A07. The [source review](sources.md) explains why a public weighted measure and actual service must remain distinct.
