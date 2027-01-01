# Independent reconstruction · Payment windows

Use three separate worksheets. All inputs and intervention assumptions are fictional. Predict before opening the [worked key](answers.md). Retain every row and keep the populations separate.

## HF-03 · Build an aging report

1. **Prepare the queue.** Open [denied claims](../../revenue/HF-03/inputs/denied.csv). Retain one row per claim. Put success and delay in a separate evaluation worksheet so they cannot influence filing order.
2. **Assign filing rights.** Each day admit new claims and give three filing slots to the earliest denials, then lower claim ID. Put a deadline 30 days after denial. Process the last eligible day before expiring anything still unfiled.
3. **Trace a claim.** Add the stored decision delay to its filing day. Only a success receives money, seven days later. Trace C003. Is it paid by age 60? By calendar day 90?
4. **Build the waterfall.** At age 60 classify each dollar once as expired, pending decision, approved unpaid, failed or paid. Sum by denial category and reconcile to original face value.
5. **Compare rules.** Reorder by descending value then ID. Repeat with a protected queue for claims within two days of expiry. Within this queue use earliest deadline, then largest value, then ID. Compare age-60 receipts, calendar-day-90 receipts and final totals.
6. **Stress the boundary.** Recompute at 14 and 60 filing days and at five slots daily. Identify the category with most unpaid value under each rule. Compare with [the complete table](results/HF-03.csv).
7. **Defend.** Explain why face value is a poor stand-in for cash collected. Describe which delay or eligibility evidence a reviewer would still need.

## HF-04 · Construct the monthly budget

1. **Separate groups.** Use [monthly bookings](../../revenue/HF-04/inputs/bookings.csv). Keep both-channel, phone-only and unreachable groups separate. Predict whether a plan can have the lowest cost per extra visit and still leave a group uncovered.
2. **Price a month.** At high response use 20% of both-channel misses for text and 50% of contacted misses for calls. Charge $0.50 per text and $2 per call to every booking approached. Add $120 once for text setup and $240 once for call setup. Price code 3 in January.
3. **Calculate an annual reference.** Apply text only throughout the year. Then compute cost and gain for all calls. Use additional kept visits in the ratio. Leave a nonpositive gain undefined.
4. **Check quarterly funding.** Make $500 available in each quarter, carrying balances forward. Attempt to call every phone-only booking. How much cash is needed by March before any other outreach?
5. **Build a small optimizer.** List all six codes per month from [the codebook](README.md). Enumerate the 216 three-month sequences. Discard any that exceed the first release. Rank by highest extra attendance, lower cumulative cost, then lower code sequence. Retain first-use flags and number of months with phone-only coverage.
6. **Extend to twelve months.** For identical flags and coverage, drop plans that cost more for no more gain. Compare final portfolios requiring 0, 6 and 12 phone-only months. Rebuild the best unrestricted annual mix from [the monthly rows](results/monthly.csv). Compare its incremental ratio with text only.
7. **Defend.** Explain why no outreach can be optimal under zero response but infeasible under an access requirement. State which input assumptions prevent using this model to predict actual attendance.

## VC-02 · Reconcile the year-end award

1. **Build annual savings.** Sum benchmark less service cost over [the twelve months](../../revenue/VC-02/inputs/network.csv). Sum member-months separately. Do not use either of the other projects' receipts.
2. **Set two gates.** At $50,000 and $90,000, calculate 50% of all positive savings when the gate is met, then separately 50% of only the excess above the gate. For negative savings use a signed 25% downside.
3. **Find the break-even point.** Compare the minimum annual savings needed for $40,000 of coordination expense, first with zero fees then with $1 per member-month outside the benchmark.
4. **Construct a cash calendar.** Start with $20,000. Charge $3,333 monthly, plus the remaining $4 in December. Pay expenses before receipts. Receive fees a month after the service month. Pay the provisional award at December close after 0%, 25% or 100% withholding.
5. **Revise service costs.** Under the $90,000 whole gate, add $1 to annual service costs. Recalculate the amount due. Reconcile in month 15 by subtracting what was already paid from final entitlement. Repeat for a $120,000 revision.
6. **Check conservation.** Confirm that closing month 15 cash equals opening cash plus fees plus signed final entitlement less costs, irrespective of withholding. Compare the lowest cash after each transaction with [the settlement output](results/settlement.csv).
7. **Defend.** Explain the difference between staying above a gate and recovering coordination expense. Why can a positive annual margin coexist with a large interim deficit?
