# Worked solutions · Contract cases

Compare your original record before changing any calculation. Award yourself one check per stage only when both the arithmetic or proposed action and its reasoning are visible. Revisit any missing evidence. The checks document practice only. A separate human assessment remains open.

## 46 · VC-03

1. The path is intake, presence check, first review, repair, recheck and completion. Attachment has the longest duration. A queue can change which repair matters most. [Map and revision](workflow.md)
2. A01 and A09 finish on day 2. A due date makes a field eligible to check. Readiness controls whether it can close at that check. A round is one file's distinct check date. The file closes after its last missing field. In parallel A08 needs 2 + 4 + 3 = 9 checks on days 3–6, four rounds. It closes on day 6.
3. On day 3, A02, A03 and A04 are each too early. On day 4, A05 and A07 close owner and A06 is still waiting for its attachment. Day 7 serves A08, A10 and A02, in that order. Day 8 serves A03, A04 and A05. A05's attachment starts day 4, is due day 5 and ready day 8. Its first check on day 8 succeeds.
4. With contact complete, A05 takes A04's slot on day 3. The owner is still missing. A06, A07 and A08 have earlier due dates for Friday's slots. The owner closes day 7. The attachment closes day 11 after four checks. Compare the ten closure dates below, ordered A01 to A10.

   | Intake | Closure dates in case order | Paper | Portal | Last |
   |---|---|---:|---:|---:|
   | Existing | 2, 7, 8, 8, 8, 14, 9, 14, 2, 7 | 46 | 33 | 14 |
   | Contact | 2, 7, 7, 2, 11, 8, 4, 8, 2, 2 | 27 | 26 | 11 |

   Total elapsed time falls by 79 − 53 = 26 case-days. The last closure measures the time to clear this batch. A05 alone takes three extra days.
5. [Decision table](results/VC-03.csv) has 144 rows. At three weekday slots, serial daily checks yield 79, 68, 60 and 53 case-days in the order none, owner, attachment, contact. With 100 slots every day those values are 59, 51, 43 and 44. Contact, attachment and owner lead 27, seven and two of the 36 schedules respectively. Reconcile with the [event log](results/field_checks.csv).
6. Complete files need zero repeat checks and close on day 2. The two-day field first becomes due and ready on day 4 and closes then. Queueing can eliminate unsuccessful early checks while delaying completion. Under serial daily checks the three-slot weekday example uses 21 checks versus 39 under unrestricted daily capacity while taking 20 extra case-days.
7. A defensible exercise answer chooses contact to minimize summed delay under the constrained schedule and flags the individual loss for A05. Log additional attempts, time spent providing details, unresolved requests and abandonment separately for both channels. A shorter queue alone does not establish better access.

## 47 · VC-04

1. A fixed annual transfer has zero increment when the excess rises by one dollar. The insurer limit can still move the entire next dollar to the provider.
2. For L19 the provider owes $90,000 + 0.2 × $95,000 = $109,000 and the insurer owes $76,000. For L20 those values are $122,000 and $128,000. The two upper shares happen to match in this comparison.
3. The capped insurer pays $75,000 gross on L19 and L20. Gross provider burdens become $110,000 and $175,000. After credit the provider bears $105,000 and $170,000 and the insurer bears $80,000 in each. L01 has zero gross burden for both parties. The provider receives $5,000 net and the insurer pays it.
4. The only shifted amounts are $1,000 and $53,000. Their sum divided by 20 gives a mean-restoring credit of $2,700. The maximum, $53,000, protects all examples. The provider means in the requested order are $81,190, $83,890 and $78,890. Rank 18 is $104,000, $104,000 and $99,000. A $5,000 credit still leaves one example worse.
5. There are 3 × 4 × 2 = 24 basic splits. Each has one uncapped comparison and nine capped offers. Of 216 capped offers, 99 meet the mean criterion while raising at least one provider burden. At the plotted shares, unlimited, $100,000 and $75,000 limits yield maxima of $122,000, $150,000 and $175,000. [Plot](results/risk.svg) · [Loss-level audit](results/loss_ledger.csv)
6. Solve 0.80 × (loss − $90,000) = $75,000. At $183,750 the cap is exhausted with zero dollars shifted yet. The provider pays all of the next dollar. In the separate uncapped zero-tail example the provider pays 20 cents moving from $149,999 to $150,000 and zero cents moving from $150,000 to $150,001.
7. At L20 the provider owes $170,000 after the credit versus $122,000 originally, a $48,000 increase despite the mean reduction. Pricing would require supported event frequencies, premiums, term definitions, expenses and review of incentives and access. These annual examples carry no such evidence.

## 48 · VC-05

1. Full and delayed profiles both include year five, so their last receipt moves to year six. The short profile's last receipt moves from time 3 to 4.
2. A single annual count applies in each active year. Three years generate $300 for each additional annual unit at zero discount and full conversion. Dividing $20,000 by $300 gives 66⅔. At 66 the balance is −$200. At 67 it is +$100, with 201 hypothetical visits avoided in total.
3. The full-profile timeline in nominal dollars is below. Each receipt row represents one additional count per active year.

   | Time | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
   |---|---:|---:|---:|---:|---:|---:|---:|
   | Expense | 22,000 | 2,000 | 2,000 | 2,000 | 2,000 | 0 | 0 |
   | Same-year receipt | 0 | 100 | 100 | 100 | 100 | 100 | 0 |
   | Delayed receipt | 0 | 0 | 100 | 100 | 100 | 100 | 100 |

4. Expenses have present value $29,091.90. The through-year-five receipt factors are $432.947667 and $337.709572. Use unrounded values. Same-year receipt yields −$84.41 at 67 and +$348.54 at 68. Delayed receipt yields −$48.88 at 86 and +$288.83 at 87. Only 68 fits the limit of 80. Year six adds $74.621540 per annual unit in present dollars. Counting it lowers the delayed threshold to 71. At capacity the delayed five-year balance is −$2,075.14 versus +$3,894.59 including year six. Use the original fractions to avoid a one-cent rounding difference.
5. In [the plotted order](results/break_even.svg), first whole counts reaching zero are 47, 60 and 73. Of [216 settings](results/VC-05.csv), 24 are feasible by year five and another five only after later collection. Use [adjacent counts](results/threshold_checks.csv) to check the exact crossings rather than reading approximate graph positions.
6. The short profile receives three payments before the deadline and requires 67 per year. The delayed profile receives only two qualifying payments and requires 100 per year. At zero conversion no count yields receipts, so the threshold is −1 and feasibility is zero.
7. At capacity, a delayed $8,000 nominal year-six receipt has present value $5,969.72. Its arrival date excludes it from the five-year decision. A defensible interpretation requires a comparison population, outcomes and access measures, evidence for the timing and amount of cash actually recoverable, and separate accounting for which party bears each expense.
