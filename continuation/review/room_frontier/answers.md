# Worked checks and defense key

## First-day clock

At 15 extra minutes, one bed, linked original list, the appointments are 0, 95, 190, 285, 380 and 475. The candidate is shown even when no start occurs. All times are minutes since opening.

| Position | Candidate | Outcome | Finish | Transfer | Bed release | Room ready |
|---|---:|---|---:|---:|---:|---:|
| 1 | 0 | done | 104 | 104 | 282 | 114 |
| 2 | 114 | done | 182 | 282 | 424 | 292 |
| 3 | 292 | late | — | — | — | 292 |
| 4 | 292 | done | 337 | 424 | 479 | 434 |
| 5 | 434 | cutoff | — | — | — | 434 |
| 6 | 475 | cutoff | — | — | — | 434 |

Blocking totals 100 + 87 = 187. The two delayed starts add 19 + 7 = 26 minutes relative to buffered appointments and 34 + 52 = 86 relative to fixed slots. The 60-minute difference equals 15 × (0 + 1 + 3). Position 5 fails both rules. Cutoff takes priority. The room has zero overtime. At zero extra minutes, positions 1, 2 and 5 complete. The same completion count hides the exchange of positions 4 and 5. A candidate at 410 passes cutoff but still needs lateness of at most 45. A bed released at finish is immediately usable.

## Scores for the original linked lists, one bed

At 60 points per cancellation, zero blocking weight and a quarter point per delayed start minute, these are total points. Divide by 1,023 for points per booking.

| Buffer | Canceled | Overtime | Blocked | Lateness | Displacement | Appointment points | Fixed points |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 286 | 1,153 | 18,180 | 7,322 | 7,322 | 20,143.50 | 20,143.50 |
| 5 | 283 | 996 | 17,764 | 6,458 | 12,518 | 19,590.50 | 21,105.50 |
| 10 | 257 | 1,774 | 17,611 | 5,594 | 18,464 | 18,592.50 | 21,810.00 |
| 15 | 252 | 1,990 | 17,215 | 4,493 | 23,588 | 18,233.25 | 23,007.00 |
| 20 | 251 | 2,211 | 16,956 | 4,081 | 28,761 | 18,291.25 | 24,461.25 |
| 25 | 295 | 275 | 16,098 | 4,093 | 29,368 | 18,998.25 | 25,317.00 |

At buffer 15, the score calculation is 1,990 + 60 × 252 + 4,493 / 4. Keeping the schedule fixed and changing to the original grid adds 19,095 / 4 points. The mask for completed cases is unchanged when only the timing reference changes. Between 15 and zero it changes. Of 771 and 737 completed bookings, 650 are common, 121 complete only at 15 and 87 only at zero. Among the 650 common completions actual starts move later in total by 8,526 minutes and lateness falls by 5,244. The difference of 13,770 is the appointment shift for that subset.

## Decision boundaries

For the buffered clock, compare 25 and 15. Their intercepts at c = 0 are 1,298.25 and 3,113.25 points, and 25 has 43 extra cancellations. Equating the two lines gives 1,815 / 43, about 42.21. At 20 the intercept is 3,231.25 and one fewer cancellation than 15 saves c points. That crossing is 118. Checking all competitors leaves 25 below the first crossing, 15 between them and 20 above 118 through 240. Adjacent choices tie at the crossings. Under the fixed clock, zero wins until 6,813 / 58, about 117.47, and 10 wins above that through 240. They tie at the crossing.

With only overtime and cancellations, 5 dominates zero. Adding fixed-grid displacement restores zero to the frontier. At c = 60 under the buffered clock, switching blocking weight from 0 to 0.25 to 1 changes the minimum from 15 to 20 to 25. A schedule can be undominated while never minimizing this particular weighted score.

## New lists and oral defense

On the new 1,003 bookings, keeping 15 instead of the new buffered winner 20 costs (17,100 − 16,986.50) / 1,003 = 0.113161 extra points per booking. It scores better on 67 days, equally on 14 and worse on 119. Zero remains lowest under the fixed reference. The second sample shares a fictional generator. It does not establish local effectiveness.

1. The fixed grid prevents a policy from changing its own timing baseline. Use the 650 common cases to show the distinction. Actual appointment and arrival data would be needed to estimate real delay.
2. A blocked room can overlap overtime and delay later starts. Additional weight represents a separate value judgment. The three blocking preferences above expose its influence.
3. Canceled cases have no start value. Compare 25 with 15. Cancellations rise by 43 even as total buffered lateness falls by 400 minutes. Show raw failures beside any timing metric.
4. A failed attempt can still result in completion after a retry. In the independent two-day control with one bed, 15 extra minutes and 10 cleaning minutes, 645 failed attempts leave 414 unresolved of 1,995 original bookings. Without retry the two counts are both 442. Do not substitute these attempts for original single-day cancellations.
5. The service owner, affected people and reviewers must evaluate conflicting outcomes, measurement, capacity, ethics and feasible constraints. Neither the clock nor any penalty represents an observed preference.
