# Worked key · Three service constraints

For each track, check seven demonstrations against your worksheet. Repeat missing steps with a changed assumption. An answer matching a total still needs the underlying calculation and a defensible interpretation. No human assessment is recorded here.

## 73 · SP-01

1. North reaches more priority zones at a 45-minute cutoff. A policy minimizing travel time alone favors a different allocation from maximizing the minimum share within reach.
2. A, B, C, E, H and I have no alternate, with 15 + 22 + 10 + 24 + 17 + 20 = 108 requests among 274 total. At North, zone I has a 52-minute route and cannot qualify. The remaining 88 priority requests compete for the session. The six other zones route 166 requests to their in-range alternatives.
3. The shortest trips are B at 12 minutes, C at 15, A at 25, H at 37 and E at 40. B takes 22 slots, C takes ten and A takes four. The total is 264 + 150 + 100 = 514 priority travel minutes. The smallest reachable share is zero.
4. A, B, C, E and H need 6, 9, 4, 10 and 7 slots for a 40% floor. They exhaust all 36. Any increase would require extra slots in A and C. Assigned travel is 150 + 108 + 60 + 400 + 259 = 977 minutes. B loses 13 slots and C loses six. A gains two, E gains ten and H gains seven. Five zones receive slots. Zone I remains disconnected.
5. [144 rows](results/SP-01.csv) represent three sites, two delays, three cutoffs, four capacities and two rules. Each scenario satisfies alternate + session + distance gap + capacity gap = 274. At North under the preceding rule those values are 166 + 36 + 20 + 52. Check [the map](results/coverage.svg) and [the allocation logs](results/zones.csv).
6. With 36 slots and the floor rule, Central changes from four priority zones receiving a session and 47.06% minimum to two and 87.50%. The disconnected communities disappear from the reachable floor calculation. At 30 minutes with disruption the reachable floor is undefined, the all-priority minimum is zero and 36 slots remain unused.
7. North's geographic minimum costs 463 additional one-way minutes across unchanged slot count, extending assignments from three to five zones. The zone-I gap remains. Real transport options, timing, capacity, demand and a justified geographic objective would require separate evidence.

## 74 · SP-02

1. A physical closure can prevent an extra staffed place from serving anyone. Earlier assignments can also occupy future places.
2. Day 1 has eight retained occupants and four free places. Three requests enter and 11 places close occupied. Day 2 releases two initial occupants, retains nine and offers three places. Four requests arrive and one remains unplaced.
3. Day 50 closes with 15 occupants. Day 51 releases four and retains 11 against a ceiling of ten. Above-limit occupancy is one, there are zero free places and all six arrivals remain unplaced. Day 52 releases five, retains six, accepts four and leaves one of five unplaced.
4. With closure the day-47 increase loses 30 additional staffed bed-days behind the physical ceiling. Of 225 peak requests, 67 are unplaced with 150 unavailable bed-days. The day-61 increase loses no added slots and leaves 60 unplaced with 120 unavailable bed-days. Day 80 still has 14 occupants under the later schedule. After two releases on day 81 the desk has zero free against 12 staffed. The base retains ten, so requests 1 and 2 are displaced under the increase.
5. [The 48 plans](results/SP-02.csv) include two bases and 46 with added inventory. Without closure the leading start is day 47 with 71 unplaced through day 120. With closure day 61 leads with 83. All accepted requests have drained by day 124. See [the chart](results/season.svg).
6. Under closure both alternations lose 15 of 60 extra places and leave 135 peak bed-days unavailable. The +1 first plan leaves 85 requests unplaced overall versus 87 starting with +2. For the day-61 increase, the [request audit](results/changed_requests.csv) gives 97 base misses − 16 regained + 2 displaced = 83.
7. Counting only the peak misses the two extra day-81 displacements. Known arrivals and stay lengths are fictional and shared across schedules. The ranking omits variability, clinical requirements and real availability.

## 76 · SP-04

1. A long early task can use the late desk's remaining capacity and displace several smaller requests.
2. Applying listed losses to each shift once yields 25,470 minutes in the 3/1 roster and 24,930 in the 2/2 roster. A shift cannot lose more available workers than the count assigned to it. This cap changes the remaining-time comparison.
3. Day 2 has two early workers and one late worker. After early tasks 1, 2 and 3 the early balances are 30 and 40. Task 4 needs 60, so it waits. Task 5 takes 30 from worker 2, leaving 30 and ten. No handoff or late-first leaves early 4 and late 3 unassigned. Transfers first spends 70 on early task 4 and leaves 20, too little for late tasks 1, 2 or 3.
4. Day 14's early transfers consume 40 + 30 minutes. The remaining 20 fit late task 3. Without transfer, late tasks 1 and 2 use 75 minutes and task 3 misses. Across the calendar, early transfers first give 189 − 87 + 77 − 1 = 178 gaps. Late-first gives 189 − 17 = 172.
5. Each of 12 underlying roster settings has seven handoff variants. [The 84 results](results/SP-04.csv) preserve 669 tasks each. Under listed losses, no extra documentation, 2/2 and ten receiving minutes, early-first uses 18,215 task minutes plus 870 receiving minutes, leaving 5,845. Late-first uses 18,345 plus 170 with 6,415 left. Both sum to 24,930. Review the [task ledger](results/tasks.csv).
6. Increasing receiving time from ten to 20 raises early-first gaps from 178 to 206 and late-first from 172 to 181. In the boundary example the required time is 75 minutes. Adding 15 consumes the exact 90 available. Adding 16 exceeds the limit by one and leaves the task unassigned.
7. Late-first reduces total gaps in this example but early misses rise from 36 to 106 versus early-first. Defensibility depends on delay limits, handoff acceptance, sender effort and proof of task completion. An assigned worker alone cannot supply these.
