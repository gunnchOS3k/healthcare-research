# Worked answers · Consult after reconstruction

## 113 · CP-05

1. Count measures missing kits. A fraction uses each district's own need in that state. A district with fewer requests can have the larger unmet share even with fewer missing kits. Coordinates locate symbols on a grid.
2. Total ordinary demand is 12 + 15 + 10 + 8 = 45 kits. Opening charges total 24. Full cost is 36 + 60 + 50 + 24 + 24 = 194 units.
3. At cap 95, ordinary fees, the count winner (5,8,3,3) serves 19 and leaves (7,7,7,5). The fraction winner (5,6,4,4) serves 19 with highest unmet share 60%. The volume winner (11,5,0,8) serves 24 and leaves East completely unserved.
4. With (3,6,1,4) and four held, commitments are 13 + 29 + 13 + 19 + 20 = 94. East needs 14 and receives 1 + 4 = 5. Gaps become (9,9,9,4), versus (7,7,11,5) with no reserve. With no shock the reserved kits stay unused and East's gap is 9 of 10.
5. At these fees and ceiling, count-optimal plans with 0, 2 and 4 held have 7,227, 4,949 and 3,116 feasible vectors. Ordinary quantities total 19, 16 and 14. The worst counts are 11, 10 and 9. Worst unmet shares are 11/14, 8/10 and 9/10. Fraction minimization at four held chooses (3,5,3,2), with largest deficit 10 and highest fraction 6/8.
6. At cap 45 and ordinary fees with four held, the count winner (4,1,0,0) leaves East unopened. An East shock leaves 14 unmet there while the four reserve units remain unused. The worst gap is also 14 with no reserve. On the map and in the area ledger, count one unused amount per state. Scale every ratio by the least common multiple of the four ordinary and four enlarged denominators to compare without rounding.
7. At 95, the largest gap falls by two and ordinary deliveries fall by five. A non-East surge leaves 90% of East unmet. The fraction rule instead delivers three ordinary kits there while allowing an extra unit in the largest deficit. These comparisons assume known needs, fixed fees and access only to opened districts. Actual priorities, reach, substitution possibilities and distribution costs remain unobserved.

## 114 · OR-04

1. Receipt to release is hold. Release to departure is queue. Departure to arrival is drive. Dwell and return affect later availability. A worst ordering gives an extreme among feasible sequences and carries no likelihood.
2. Each of N, C and S has three calls. Ties occur at minutes 0 and 26. The nearest rank is ceiling(8.1) = 9. North to N, C, S is 3, 8, 15 minutes. Hub is 8, 4, 8. South is 15, 8, 3.
3. With ordinary travel and exact ascending ties North+South gives means 18⅓, 23⅔ and 11⅔ minutes. The largest response is 34. Queues sum to 119. Reversing just the minute-26 pair brings the highest mean to 31⅔ and peak to 58.
4. In the specified 20-minute order, the initial calls return at 18. Calls 3 and 4 leave at 20 and return at 44 and 35. At release 40 the South token is free and goes to N for 15 minutes for call 6, while North would require waiting until 44. Call 8 then reserves North until 82 and call 7 reserves South until 120. Call 5 received at 22 releases at 40, leaves at 82 and arrives at 90. Hold 18 + queue 42 + drive 8 = 68.
5. North+South ordinary, 20 minutes, has a highest mean of (20 + 68 + 69)/3 = 52⅓ minutes for C. N averages 33 and S averages 11⅓. For the trace in step 4 the largest elapsed time is 69. Across all orderings the peak is 71. The sequence maximizing one statistic need not maximize another.
6. Exact release yields 2! × 2! = 4. Ten minutes yields 2! × 3! = 12. Twenty minutes yields 2! × 2! × 4! = 96. Hold totals are 0, 30 and 80 minutes. With ten calls the p90 position would be ninth, allowing a tenth response to exceed it.
7. Exact release favors North+Hub at 31 minutes versus North+South at 31⅔ and Hub+Hub at 32⅓. At 20 minutes Hub+Hub has 45⅓ versus 52⅓ and 53⅓ for North+South and North+Hub. Batch holding can move waiting outside the reported queue. There are no priority, real geography, staffing, road or field constraints.

## 115 · OR-05

1. Savings equal local total minus shared total. A local alternative in a shared run inherits prior transfers. It cannot replace a matched all-local run for calculating savings.
2. Seven requests originate at A, three at B. With both open at zero, A waits 0 + 3 + 5 + 5 + 7 + 8 + 7 = 35 hours. B waits 0 + 1 + 0 = 1 hour. Local total is 36.
3. At opening zero, the one-vehicle totals for one-way durations 1, 2, 4, 7 are 24, 29, 42 and 40. Savings are 12, 7, −6 and −4. Changes for B are +8, +9, +15 and +7. The vehicle limit does not change the earlier totals in this trace.
4. Request 2 uses B from 2 to 5, so A knows 5. Request 4 from B occupies 5 to 9. That booking made at hour 2 becomes visible at 8. Request 6 arrives at hour 4. The vehicle is back by 4 and reaches B at 6. The reported forecast is 6, current A alternative is 8 and actual remote start is 9. Acting on the report costs an extra hour for that decision.
5. With a six-hour lag and two-hour trip, report makes two moves and one fails to improve. A and B wait 14 and 16 hours. Check inspects four predictions, vetoes three, moves one and gives 19 and 10 hours. Savings change from 6 to 7 hours against the same 36. Outward transport falls from four hours to two. It is already included in elapsed waiting.
6. Report shifts are −21 and +15, summing to −6. Check shifts are −16 and +9, summing to −7. A message due now counts. Equal predicted and local starts keep the request local. Equal actual and local starts trigger a veto if the forecast showed a gain. Each trip locks the vehicle until departure plus twice the one-way duration.
7. Check saves one hour in total but adds five at A and removes six at B. With a four-hour trip it leaves 42 total hours and shifts 15 extra hours to B. True current availability does not reveal future local bookings, and an earlier transfer can occupy slots they later need. The instant check lacks delay and expense. The fictional requests carry no suitability or clinical information.
