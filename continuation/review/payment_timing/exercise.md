# Practice ledger • Which receipt changes the low point?

Use fictional units throughout. Start with [months.csv](../../../projects/VC-01/months.csv), a 30,000 opening balance, a two-month lag and no settlement until month 16. Pay monthly costs of 6,000 plus 75 per visit in equal parts on days 10 and 25. Each ordinary receipt is 14 per member, multiplied by 1.04 when the process score is at least 90 and 0.96 otherwise. Receipts arrive on day 28 unless prioritized to day 5.

## Reconstruct before opening the key

1. Compute months 1 and 2 costs. Neither month has an ordinary receipt. What remains at the start of month 3?
2. Calculate the receipt earned in month 1 and the two halves of month 3 costs. Record month 3 balances on days 10, 25 and 28 with late processing. Count negative closes in that month. Repeat with the receipt on day 5.
3. Carry the same month 3 closing balance into month 4. Calculate month 4's lowest balance before a late receipt. Does moving the month 1 receipt earlier change month 4?
4. If only one invoice can move to day 5, compare moving invoice 1 versus invoice 2. Check against the one-slot row in [the results](tables/frontier.csv) for linked, lag 2, outside 100, settlement month 16 day 28.
5. Explain why fixing all month-end balances leaves the answer to an earlier due-date question unresolved.

## Key

**1. Opening month 3.** Costs are 12,750 and 13,125. The opening amount is 30,000 − 12,750 − 13,125 = 4,125.

**2. First receipt.** The month 1 process score is 88. Its 980 members produce 980 × 14 × 0.96 = 13,171.20. Month 3 has 104 visits, giving a cost of 13,800.

| Timing | Day 5 | Day 10 | Day 25 | Day 28 | Negative closes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Late | 4,125.00 | −2,775.00 | −9,675.00 | 3,496.20 | 18 |
| Early | 17,296.20 | 10,396.20 | 3,496.20 | 3,496.20 | 0 |

Days 10–24 contribute 15 negative closes under late processing. Days 25–27 add three. Their combined shortfall is 15 × 2,775 + 3 × 9,675 = 70,650 amount-days.

**3. Next month.** Month 4 costs 13,200. Before receipt the late calendar reaches 3,496.20 − 13,200 = −9,703.80 on day 25. The month 2 receipt is 990 × 14 × 1.04 = 14,414.40. Month 4 closes at 4,710.60. Altering invoice 1 cannot change this month because invoice 1 was fully collected in month 3 either way.

**4. One early slot.** Invoice 1 removes the month 3 deficit. Invoice 2 removes the deeper month 4 deficit. The [full trace](tables/trace.csv) shows that the remaining months have shallower shortfalls. For the minimum-balance objective invoice 2 therefore changes the required offset from 9,703.80 to 9,675.00. This conclusion is conditional on the invented calendar and full foresight.

**5. Oral defense.** Explain why moving a payment inside its scheduled month preserves the ending balance. Then distinguish the deepest shortfall, the number of negative days and the sum of their magnitudes. A single-day shortage of 100 and a ten-day shortage of 10 have identical amount-days but different minimum balances. No interest, new funding or lost services are modeled.
