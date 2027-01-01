# A03 | Separate worked key

## 1. Unit checks

The 13 rows sum to 1,520 paid hours, 1,206 required coverage hours and 64 four-hour requests. District capacity counts weekly slots, visit cost is per slot, staff time is hours per slot and setup time is hours per activated district each week. There are 9 × 7 × 6 = 378 triples. The district ceiling limits time already inside the paid pool. Treating it as additional paid time creates unsupported capacity.

## 2. Weekly menu

At floor one the least plan (1,1,1) costs 450 and needs 1 + 2 + 2 + 1 = 6 hours. For any eligible plan, time equals slots + B + C + 1, at least slots + 3. Twelve slots require B + C ≥ 4 because A ≤ 8. Twelve would therefore need at least 17 hours. The triple (8,1,2) yields 11 slots in 15 hours at 1,300. This reaches the ceiling.

## 3. Separate controls

With 13 hours left for districts the best old pilot gives (8,1,1), ten slots, 13 hours and 1,150. Ten with a district minimum of two would need 15 hours. In the office pilot the first four residual hours are 36, 32, 21 and 8. Blocks assigned are 4, 6, 3 and 2. Closing backlogs are 0, 0, 0 and 4. The separate pilots drew on different time rules. In the joint model the full office allocation of week 4 would leave no hours for district service.

## 4. Joint ledger

Week 1 has 120 + 12 − 88 − 8 = 36 hours left. Four blocks and 15 district hours leave five hours idle. No later request can be brought forward. Week 4 has 112 + 12 − 108 − 8 = 8 hours. The triple (3,1,1) spends 650 and uses eight hours for five slots. Six requests remain. Losing eight hours removes all district time in week 4, so even six hours for the minimum plan are unavailable. A failed weekly promise has no feasible quarterly slot total.

## 5. Exact comparison and proof

With teaching, minimums 0 and 32 both select 137 slots and 39 blocks. Minimum 64 selects 65 slots and 64 blocks. Without teaching the corresponding pairs are (143,61), (143,61) and (140,64). Teaching first gives losses of 143 − 137 = 6, then 137 − 65 = 72. Research first gives 143 − 140 = 3, then 140 − 65 = 75. The overall 78 includes an interaction of 78 − 6 − 3 = 69. It cannot be assigned entirely to one function without a convention.

**Why 137 is sharp.** In week 4 there are only eight residual hours. The district floor requires at least three hours beyond the slot count. Week 4 can supply at most five slots. The other 12 weeks each have a ceiling of 11. The total is at most 12 × 11 + 5 = 137. The [weekly witness](results/weeks.csv) for the 32 target achieves this with 39 blocks.

**Why 65 is sharp.** After coverage and teaching the pool is 1,520 + 156 − 1,206 − 104 = 366 hours. Full research consumes 256, leaving 110 for district slots, setup and idle time. In week 1 only four requests are released, so at least 36 − 16 = 20 hours must go toward district activity or idle time that week. At most 90 hours remain for these uses in the other 12 weeks. Their minimum overhead is 12 × 3 = 36 hours beyond the slot count. Together with at most 11 slots in week 1, the upper limit is 11 + 90 − 36 = 65. The witness schedules 4, 6, 3, 0, 7, 8, 6, 2, 7, 6, 4, 3 and 8 blocks. Weekly slots are 11, 5, 6, 5, 3, 3, 4, 5, 5, 4, 5, 3 and 5. The backlog sum is 20 block-weeks.

At fixed cumulative slots, more scheduled blocks so far cannot reduce the maximum possible new cumulative total. Update with the smaller of cumulative releases and prior blocks plus this week’s block capacity. Any fewer blocks can be obtained by dropping scheduled blocks without changing service. Searching the resulting totals recovers the same slot maximum for every exact count. It does not by itself resolve the secondary backlog and spending ties.

## 6. Weight and disruption tests

For a count k use the greatest of zero and all (V(j) − V(k)) / (k − j) for j below k as the lower bound. Use the least (V(k) − V(j)) / (j − k) for j above k as the upper bound, or infinity if no larger j is feasible. At counts 53, 60 and 64 the slot counts are 109, 81 and 65. Comparing 60 with 53 requires λ ≥ 4 and comparing 60 with 64 requires λ ≤ 4. At λ = 4 every count from 53 through 64 ties at 321. No other feasible count wins there. A weight alone cannot force 60 uniquely.

Across all settings, 288 of 1,152 minimum decisions are feasible. With eight teaching hours, floor one, budget 1,400 and a full research target, the loss scenario fails in week 4 at relief 12. At relief 20 it permits 126 slots and costs 13 × 20 × 45 = 11,700 for relief. At budget 1,400, no teaching, floor three, relief 12, no loss, every weekly service requirement fits but only 59 blocks can be assigned. The quarter target 64 fails. A budget of 500 fails floor two even with spare time since the minimum costs 900.

## 7. Example oral defense

Both activities consume the same limited hours. Each can use slack when protected alone. Once the slack is gone, the second protection competes with additional slots. Week 13 requests can use only week 13 hours here. Unspent hours expire. A ledger cannot verify whether someone did uninterrupted research. Teaching might coincide with supervision during a visit, or qualified people might be unavailable when needed. District promises say nothing about who seeks or reaches care.

A credible next comparison would require authorized aggregate workload and scheduling summaries with overlapping activity identified separately, eligibility and continuity checks, and a held-out calendar evaluated with only advance information. Humans must agree on the service commitments and trade-offs. Project funding eligibility, milestones, effective dates and start dependencies belong in the separate grant-calendar study. No one’s performance, preferences, funding or endorsement follows from this exercise.
