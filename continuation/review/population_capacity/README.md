# Population services · Who remains uncovered?

[Practice kit](Practice.zip) · [Seven stages per project](lesson.md) · [Worked answers](answers.md) · [Design](design.md) · [Prior exercises](../../populations/README.md)

Private, AI-assisted analysis of fictional administrative calendars. These three exercises count travel requests, admissions and support tasks separately. They share no real population, verified staffing levels or funding scale. Each comparison holds its own resources fixed. The exercises provide no clinical or staffing recommendations.

## 73 · SP-01 · Maternal outreach with a finite session

[Coverage map](results/coverage.svg) · [144 scenarios](results/SP-01.csv) · [1,728 zone allocations](results/zones.csv)

At North with no disruption, a 45-minute limit and 36 slots, shortest-first assignment reaches three of the six priority zones. Requiring the highest feasible minimum share across reachable priority zones reaches five. Nineteen slots move between zones. The same 36 assignments require an additional **463 one-way travel minutes** overall. Zone I still has a 52-minute journey. Its 20 requests cannot meet the travel limit.

| Site under the minimum rule | Priority requests in range out of 108 | Priority zones assigned out of six | Smallest share among reachable zones | Priority travel minutes | Added minutes over shortest first |
|---|---:|---:|---:|---:|---:|
| Central | 73 | 4 | 47.06% | 1,367 | 125 |
| North | 88 | 5 | 40.00% | 977 | 463 |
| West | 81 | 4 | 41.67% | 970 | 370 |

![Six illustrative coverage maps for 36 outreach slots](results/coverage.svg)

The first five controls give site, north-row delay, travel limit, outreach slots and assignment rule. All three sites have a minimum of zero when every priority zone remains in the comparison. A high reachable minimum can be misleading. At disrupted Central it rises to 87.5% while just two priority zones remain within 45 minutes.

Each scenario preserves all 274 requests. A within-limit alternate takes its own requests first. Priority zones have no alternate at all. The remaining session slots go to qualifying requests lacking an in-range alternative. The model records unmet demand from distance and capacity separately. The minimum is blank when no priority route qualifies. Travel minutes cover assigned requests only. The grid is schematic. It lacks observed routes, alternate capacities, accessibility, actual uptake or eligibility data.

## 74 · SP-02 · Pediatric seasonal inventory

[Unmet-demand chart](results/season.svg) · [48 calendars](results/SP-02.csv) · [5,952 daily inventories](results/inventory.csv) · [889 changed request assignments](results/changed_requests.csv)

Each added plan supplies exactly 60 staffed bed-days during the 40-day peak. With no physical closures, a continuous increase beginning day 47 leaves 71 requests unplaced through day 120. With six physical places closed on days 51–60, day 61 is the leading tested start. In the latter comparison, the day-61 plan puts all added capacity outside the closure. It reduces peak misses by seven versus day 47, then loses two of those gains after the peak.

| Six places closed | Extra capacity lost behind closure | Peak unavailable bed-days | Peak unplaced out of 225 | Days 81–120 unplaced | All unplaced |
|---|---:|---:|---:|---:|---:|
| Twelve staffed, no increase | 0 | 180 | 76 | 11 | 97 |
| Add three from day 47 | 30 | 150 | 67 | 11 | 88 |
| Add three from day 61 | 0 | 120 | 60 | 13 | 83 |
| Alternate +1 then +2 | 15 | 135 | 63 | 12 | 85 |
| Alternate +2 then +1 | 15 | 135 | 65 | 12 | 87 |

![Unplaced demand by extra capacity start date and physical closures](results/season.svg)

The controls are physical places closed and the plan. Every day starts with releases. Prior occupants remain, even above the new ceiling. The lower of staffed and physical limits governs each new assignment. Each day's admissions form a prefix of that day's original list. Extra capacity lost counts only incremental staffed places rendered unusable by the closure. Its complement is added usable inventory. Day 124 confirms the drain. The preferred flag compares only the 23 equal-budget schedules for the same closure, minimizing total misses, peak misses and then above-limit occupant-days. These rankings use one known request schedule. Actual capacity, occupancy rules, release timing, staff skills, admissions and uncertainty require independent evidence.

## 76 · SP-04 · Residential support tasks after an absence

[Coverage gap report](coverage_gaps.md) · [84 roster comparisons](results/SP-04.csv) · [56,196 task records](results/tasks.csv)

Under listed absences, two workers scheduled per shift, no documentation increment and ten minutes per accepted handoff, processing the existing late list first leaves 172 tasks unassigned. Giving transferred work precedence leaves 178. But early gaps rise from 36 to 106 when the late list takes precedence. The [report](coverage_gaps.md) identifies which tasks change, how the minutes balance and what happens when transfers take longer.

The first five controls are scheduled early count, absence pattern, documentation increment, priority order and receiving cost. All 669 requests retain their day, original shift and ID. A receiving assignment has no verified completion. Actual delay tolerance, duties, qualifications, sender effort and confirmation of completion are missing. [G08](../dossiers/G08.md) would also require a separate validated transition process.

## Reproduce and continue

Run here with Python 3.9 or newer. Choose a new replay directory. To attempt reconstruction, extract [Practice.zip](Practice.zip) and start at lesson.md. It contains only three original synthetic inputs and the exercise instructions.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [local freeze](frozen.txt) and [source hashes](inputs.sha256) record the design following pilot review. All [six control tables](results/controls.csv) matched across 8,696 records. The [checks](checks.txt) independently allocate slots one at a time, enumerate a small exact case, count all prior admitted cohorts, replay the 84 support rules with a different worker selection method, and compare every result and the practice kit byte for byte.

Human review and independent training demonstrations remain open. The [G07](../dossiers/G07.md) question still needs a common budget, intervention costs and evidence supporting any proposed minimum. Assigning a single value to road minutes and hospital inventory would require a justified objective. These studies do not authorize deployment, publication or outreach.
