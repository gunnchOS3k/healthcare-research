# D02 • Can the return be chosen after a walk-in visit?

[Source and literature notes](evidence.md) · [Publication checks](venues.md) · [Pre-recorded rules](design.md) · [Seven stages](learn.md) · [Six raw inputs](results/practice.zip) · [Separate answers](answers.md)

Private exploratory study, 1 January 2027 UTC. AI-assisted, with independent **computational** checks. No human validation, route verification or real service change. Do not use these timepoints for travel or booking.

**The return decision matters even if the schedule is the same.** In the Tuesday scenario with transfers lasting 5–30 minutes in each direction, permitting one hypothetical extra return on a quarter-hour grid lowers the maximum tolerable waiting time needed to cover two departures from 207 to 160 minutes when return choices are fixed in advance. Waiting to choose the return until ready lowers that requirement to 105 minutes. Under a 90-minute limit, even the best extra time protects only one outbound row.

The [posted timetable](https://michigancityin.gov/wp-content/uploads/2025/07/Transit-Triangle-Commuter-Sheet.png) and [walk-in intake page](https://www.swansoncenter.org/access-center/) still give different street numbers, 7002 and 7224 W 400 N. The provider describes registration order and possible deferred intake. These inputs cannot verify that an arriving person could reach the correct entrance, be seen, make a connection or return home. The number of verified complete journeys remains **zero**.

## What was tested

[Decision table](results/travel.csv) · [Readiness and exclusions](results/intervals.csv) · [All candidate schedules](results/schedules.csv)

A protected outbound row must work for every combination of the stated delays, transfer times and total visit duration. The return clock starts when there has been enough time for the return transfer and an additional ten-minute boarding allowance. The reported wait excludes that allowance. The threshold is the smallest allowed maximum idle time under which at least two outbound rows are protected on one schedule. It does not count people, buses used or completed visits.

| Tuesday, link maximum 30 | Return policy | Least wait limit for two rows | Extra time attaining it, local minute | Rows protected at 90 minutes |
| --- | --- | ---: | ---: | ---: |
| No extra time | Flexible | 207 | None | 0 |
| One extra, 15-minute grid | Fixed | 160 | 765 | 1 |
| One extra, 15-minute grid | Flexible | 105 | 780 | 1 |
| One extra, 1-minute grid | Flexible | 104 | 778 | 1 |

The last column uses a separately optimized schedule. At a limit of 90 the quarter-hour flexible choice adds minute 795. It protects row 2 with at most 87 idle minutes. The minute 780 solution for a target of two rows protects neither at 90. Tuesday, Wednesday and Thursday give the same principal thresholds in this small schedule. Later closing alone cannot restore a missing last return.

**Hand check.** The first row is ready across minutes 675–760. The second spans 722–862. Without another time the first row’s earliest readiness leaves 882 − 675 = 207 minutes. With an added time of 780, the first row waits at most 105 minutes. For the second, a person ready just after 780 could wait almost 102 minutes for 882. A limit of 105 covers both continuous intervals. At 104 these intervals cannot both be covered with any quarter-hour addition. The immediately lower grid choice of 765 leaves a 117-minute gap to 882. Earlier additions cannot close that gap for row 2 and later ones increase the wait at 675. Under fixed choice a single return must cover all of row 2, so 882 − 722 = 160 minutes with the optimum addition serving row 1.

**Why endpoints alone fail.** For row 2, supplement 765 and a 90-minute idle limit, readiness at 722 and 862 works. The covered intervals are 675–765 and 792–882. Every instant strictly between 765 and 792 fails. At 765.5 the next listed return is 116.5 minutes away. The ledger flags this failure in endpoint_false_90. Equality at either boundary is allowed.

**Stress cases.** Removing return row 3 raises the flexible two-row threshold to 165 minutes at quarter-hour spacing. Raising the longest visit to 240 minutes or disallowing all waiting before opening leaves fewer than two possible departures. At link maximum 45 the flexible quarter-hour threshold is 120 minutes and none pass at 90. Failure of either physical link or same-day intake blocks every opportunity. These are deliberately adverse assumptions, with no estimated probabilities. The original [fixed appointment test](../transport_bound/README.md) remains a separate question.

## D01 boundary • what can household estimates establish?

[Household vehicle estimates](results/areas.csv) · [Regional bounds](results/boundary.csv) · [Tract arithmetic](results/tracts.csv)

The 2020–24 ACS no-vehicle shares with the earlier approximate 90% margins in percentage points are Chicago city 26.59 ± 0.44, Lake County 7.19 ± 0.55, Porter County 3.38 ± 0.68 and LaPorte County 4.76 ± 0.88. A city and three counties have different geographic frames. Chicago is a separately reported comparison only. No Chicago travel estimate appears here.

Across 206 Indiana tracts, including five with zero estimated households, the retained point estimates describe 307,402 households. Among these, 18,435 have no vehicle and an estimated 13,269 have neither a computer nor a broadband subscription. The latter reproduces [D01’s estimate](../access/README.md). No joint vehicle and digital tabulation is used.

| Fixed point estimates | Lower overlap | Upper overlap |
| --- | ---: | ---: |
| Lake, respecting tract counts | 0 | 7,636 |
| LaPorte, respecting tract counts | 0 | 1,227 |
| Porter, respecting tract counts | 0 | 1,274 |
| All three, respecting tract counts | 0 | 10,137 |
| All three, using only pooled counts | 0 | 13,269 |

For each tract with N households, D in the joint digital category and V with no vehicle, any shared count J between max(0, D + V − N) and min(D, V) permits nonnegative cells J, D − J, V − J and N − D − V + J. The endpoints can be attained independently in each tract. The combined upper bound therefore falls by 3,132 compared with pooling first. These are feasible integer tables conditional on published estimates. They do not propagate survey uncertainty or establish actual overlap. No personal linkage, mode choice, substitution of telehealth, eligibility, attendance or use of care can be inferred.

## What to verify next

1. Reconcile stop identities, boarding direction, accessible crossings and entrance paths using authorized current evidence. Verify trunk and feeder service dates, transfer and return to origin, and safe waiting arrangements. Neither link duration has been measured.
2. Establish queue, same-day capacity, accessibility, cutoffs, costs and whether a return could be chosen dynamically. Quantify delays and validate timing against independent observations. The added return is purely hypothetical.
3. The registered comparison of car and transit to matched sites from population-weighted origins remains open. No valid current road times, complete service network, measured paths or comparable Chicago setting are supplied. Keep geographic reuse with G09 explicit and separate D01’s outreach question.
4. Resolve the [publication and attribution record](venues.md), applicability of human and institutional reviews, the earlier public versions and independent source checks. The [three primary comparisons](evidence.md) show extensive overlap with existing travel research. No novelty, permission or submission status is asserted.

## Rebuild

[Controls](results/controls.csv) include four historical area rows, 24 timetable scenarios and matching lab rows, 640 fixed-pair windows, 258 summary rows and 32 earlier minimum waits. The [independent check](independent.py) tests 80 summaries, 68 link intervals, 11,226 candidate settings and all 206 tract limits. The [ten tests](test_access.py) include interval boundaries, impossible states, malformed inputs, small table enumeration, packet purity and isolated byte reproduction. [Run log](verification.txt).

Run inside this directory with Python 3.10 or later. Use a new directory name each time. No network access or extra software is needed to reproduce the tables. Parent records remain read-only.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```
