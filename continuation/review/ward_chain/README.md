# HA-03, HA-04 and FS-02 · Which minutes reached the waiting list?

Private teaching simulation, 1 January 2027. The eight initially occupied rooms are the only targets of the changed tasks. New episodes keep their earlier discharge work and 45-minute cleaning. The basis is the [operations ward](../../operations/protocol.md), with placement possible at cleaning completion. The [center office](../../center/feedback/design.md) and its separate authorization delays are outside this model.

**The combined change saved 1,104 minutes of waiting in the nine-early-request example with two protected vacancies.** Adding the two separate savings would predict 1,017 minutes. With a heavier arrival pattern the interaction can reverse direction. These are conditional comparisons in a fictional simulation. No implementation, quality or cost advantage in a real setting is established.

## A reproducible contrast

Use nine early and four late requests, standard cleaning shifts, a 300 m route and two protected vacancies. Each row keeps the same eight physical rooms and the same request IDs. Discharge cuts halve both parallel tasks, rounding residual minutes upward. Earlier initial cleaning takes 30 minutes. Both changes stop after the first eight episodes.

| Initial timing | Early wait | Late wait | Total wait | Saved vs unchanged | Unplaced at midnight |
|---|---:|---:|---:|---:|---:|
| Unchanged | 2,950 | 980 | 3,930 | 0 | 1 |
| Halve discharge tasks | 2,773 | 975 | 3,748 | 182 | 1 |
| Shorter cleaning | 2,725 | 370 | 3,095 | 835 | 0 |
| Both changes | 2,486 | 340 | 2,826 | 1,104 | 0 |

Waiting is summed across requests in minutes. Modeled turnover costs $1,145 in each row, covering two days of crew shifts and carts plus 21 kits. No intervention or labor redesign cost is supplied. A protected slot can still delay earlier arrivals. Under both timing changes, pooling in this example gives 1,155 total waiting minutes compared with 2,826 under protection. At 16 early arrivals on the same roster and route, protection with both changes lowers late wait from 3,330 to 1,935 but raises early wait from 3,255 to 8,066.

## Follow the initial rooms

In the combined nine-early example, 335 minutes of nominal task reduction include 105 minutes of overlap. Actual departures advance 230 minutes in total. Cleaning labor falls by 120 minutes and waiting for cleaners falls by 541. The resulting net change in first readiness is 891 room-minutes. This comprises 894 minutes of earlier readiness and three minutes of later readiness.

| During the 894 earlier room-minutes | Minutes |
|---|---:|
| Occupied by a later episode | 320 |
| Waiting for or undergoing a later turnover | 260 |
| Vacant with no queued request | 32 |
| Vacant with a queue during protection | 282 |

The last two rows give 314 minutes of unrealized early availability. Each minute is assigned once from a room's first new readiness until its former readiness. This diagnostic does not classify later turnover as occupied time or convert room-minutes to wait savings. The wait total follows each request even if it changes rooms.

The largest local shift occurs in room 8. Originally it departs at 1305, misses a cleaning slot before the shift ends at 1380 and becomes ready at 1905. Under both changes it departs at 1268, starts cleaning at 1295 and becomes ready at 1325. Its 580-minute advance includes 528 minutes of reduced cleaning queue. L20 takes it immediately, leaves at 1645 and waits for a later turnover. The 320 occupied minutes and 260 minutes awaiting turnover exactly fill the advance interval. Conversely, I03 becomes ready three minutes later because I02 wins a departure-time tie.

## What the full set shows

Across 136 fixed contexts, joint wait savings exceed the sum of separate savings in 89, fall below it in 27 and match in 20. With 16 early arrivals, standard shifts and 900 m travel, the interaction is −1,110 minutes with pooled rooms and +893 minutes with two protected vacancies. The separate interventions can remove the same delay, or together make a shift boundary attainable. The signed difference is computed within each context. It cannot identify an individual's cause of waiting or the prevalence of any scenario.

## Offline data and verification

- [Comparison](results/comparison.csv) has 544 rows. The six control columns are early request count 0–16, roster standard or staggered, route metres 300 or 900, reserve 0 or 2, initial cut percent 0 or 50, and initial clean minutes 45 or 30. Four late requests arrive in every row. Compare to cut 0 and clean 45 at the same first four keys. Positive wait_saved_min or board_reduction indicates a reduction. Board counts requests outstanding immediately after minute 1440. Night minutes count only waiting after that instant.
- [Interaction](results/interaction.csv) uses both saved minus discharge-only saved minus cleaning-only saved. [Reservation](results/reservation.csv) uses held minus pooled raw outcomes. [Initial room accounting](results/headstarts.csv) gives eight rows per setting, including signed cleaning queue reductions. [Episode times](results/episodes.csv) uses absolute minutes from the first midnight. A room remains unavailable until cleaning ends. If two departures tie, lower visit ID goes first. The paid roster continues through the final assigned cleaning shift.
- [Design](design.md) and [input hashes](freeze.sha256) were frozen locally before measurement. [Implementation](ward.py) checked 136 prior schedules, nine initial task settings and 96 isolated room cleanings. [Eight tests](checks.txt) include separate minute-by-minute dispatch on 96 settings, independent room, queue and crew accounting on all 10,880 episodes, a deliberately invalid one-minute overlap and byte regeneration. No independent human replication has occurred.

Start with [the learning exercise](learn.md) and [separate key](answers.md). From this folder on Python 3.14.7 use the standard library only. The last command exports to a new directory.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B ward.py fresh
```

The roster, cost, demand, travel and activity times are fixed assumptions. Cleaning quality, displacement of workload, staffing protections, evidence of actual task overlap and authorization rules would require separate evaluation and permission. No change to actual care, discharge or cleaning is advised.
