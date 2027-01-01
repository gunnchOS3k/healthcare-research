# Worked answers · Quality denominators

## HQ-01

1. In this panel the median stays at 21.00% while the strict included count falls from 84 to 37. A point estimate alone hides the loss.
2. There are 114 facility IDs and 228 rows. The target READM_30_HF spans July 2023 through June 2025. Hybrid_HWR spans July 2024 through June 2025 and describes a different population. Each facility therefore contributes at most one target score.
3. At the strict 300 floor the target counts are 17 small, seven unavailable, six partial, 47 below floor and 37 included. Their sum is 114. Keep the other 114 rows in a separate out-of-scope category.
4. The 19th score of 37 gives the median. Retain 27 scores. Their middle position is 14. Discarding the ten highest retains original position 14 as the median, 20.60%. Discarding the ten lowest moves it to original position 24, 21.50%. Width is 0.90 percentage points. Retention is 27 ÷ 114 = 23.68%.
5. At floor 1, permitting the partial flag admits 90 compared with 84 when excluded. At 300 it admits 39 compared with 37. Four of the six partial rows also miss the higher volume threshold, explaining why exclusions cannot simply be added across overlapping reasons.
6. Delete 25 to average 9 and 10 for 9.5. Delete 3 to average 10 and 20 for 15. Those are the extreme retained medians. Removing all values leaves the median undefined.
7. A deletion analysis quantifies sensitivity to omitted facilities among those already selected. It cannot recover suppressed scores or supply facility-level precision. No retained row contains both interval endpoints. Coverage, cohort alignment and uncertainty must be addressed before a ranking could be defended.

## HQ-02

1. Ownership can be late. Record the confirmation time and compare it to the original deadline.
2. R09 opens at 215 and is due at 235. R10 opens at 230 and is due at 240. Lead A ends at 240. Shared cover ends at 210. Their service times are 15 and 20 minutes respectively.
3. With the 90-minute absence and immediate cover, R09 occupies lead A from 215 to 230. The same lead cannot finish R10 until 245, outside its shift. R10 is the only ticket still unassigned.
4. The new desk takes R10 from 230 to 240. Success at the exact deadline gives ten timely reports and zero misses. After a failed confirmation the retry occupies 240–250. It leaves nine timely, one late, zero unassigned and 1 ÷ 10 = 10% missed. Both settings pay for 40 minutes. Desk activity is ten versus 20 minutes. The original roster contributes 165 active minutes in each case.
5. Without A or original cover, seven reports lack initial owners. At 230 the new desk can handle four ten-minute attempts. Four successful attempts yield three timely, four late and three unassigned overall. Losing the first confirmation gives three timely, three late and four unassigned. Both cases have seven misses and 100 active minutes, of which 40 belong to the new desk.
6. A complete 240–250 confirmation is timely. A dropped confirmation consumes the remaining ten minutes and leaves no retry slot. Requiring another five minutes makes the initial attempt infeasible. Both leave the ticket unassigned, with different occupied minutes.
7. Late counts exclude unfinished tickets. Count both kinds of miss over all original reports. A confirmed owner alone does not document investigation, corrective action or closure.

## HQ-03

1. Resolving more records overall can still leave the highest-missing channel untouched. At budget 24 the two rules select different packets.
2. A has 112 screened less five repeats and seven short windows, leaving 100 eligible, with eight events, 72 clear and 20 unknown. B has 111 screened less six repeats and five short windows, leaving 100 eligible, with 12 events, 78 clear and ten unknown. The initial known gap is 100 × (8/80 − 12/90) = −3.333333 points.
3. A phone costs eight points and resolves five. A web costs 24 and resolves eight. B phone costs six and resolves five. B web costs eight and resolves three. At most 24 points permit nine masks including the empty selection. They are 0, 1, 2, 4, 5, 8, 9, 12 and 13.
4. Mask 13 spends 22 and leaves A at ten events among 85 known, B at 13 among 98. The known gap is −1.500600 points. Remaining unknowns number 15 and two, giving extremes 10 − (13 + 2) = −5 and (10 + 15) − 13 = +12. Width is 17 points. A web still lacks 12/40 = 30%. Mask 2 spends 24, leaving 13/88 and 12/90 known event rates. The gap is +1.439394 points. With 12 and ten unknowns the extremes are −9 and +13, width 22. The largest missing share is 8/60 or 6/45, both 13.333333%. The gap rule selects 13, the channel rule 2.
5. The gap-width curve begins at 30 points with no work. It reaches 17 by budget 22 and nine at budget 46. The [portfolio table](results/packets.csv) shows the intermediate masks. Each endpoint comes from an integer assignment after the selected reviews.
6. With all packets A has 15 established events and seven unknown, B has 13 and two. Assign no additional events in A and both in B for a 15–15 tie. At budget 45 all four together are unaffordable. The gap rule selects A phone, A web and B phone, leaving the full gap range −3 to +9. Both signs become possible.
7. The selected packet yield is already known from the synthetic records. For new data the office would need review effort by channel and defensible information about resolution yield. Eligibility, follow-up completeness and group differences would also need examination. A gap cannot identify a program effect.
