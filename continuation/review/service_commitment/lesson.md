# Practice · Make two separate decisions

Use a new page for each exercise. Write down the clock, the denominator, the rule that disqualifies an option and the next assumption that needs validation. Keep your attempt before consulting the [worked answers](answers.md).

## A. An evening week closes

1. Filter [the clinic month table](results/clinic_months.csv) to receipt 80, fixed 4200, weekly refill limit 1 and switch cap 2. Sum the 12 attendance, daytime move and replacement counts. Calculate net added visits, annual contribution and month-one contribution. Use $30 per evening attendance and $40 lost per displaced daytime visit. Count fixed cost once per month.
2. In the [closure table](results/clinic_closures.csv) find week 27. What is lost from the annual result? Explain why removing all bookings at $80 each would give the wrong adjustment. Calculate the lowest whole-dollar receipt that would cover the year after this closure.
3. Now lose week 18 instead of week 27. Sum the first five month-end contributions, removing only the week 18 contribution from attended evening visits. Compare the cash shortfall with the shortfall under week 27. Identify which risk a positive annual balance misses.
4. The example permits at most 52 lost daytime visits. Suppose just one expected replacement fails under the two-switch policy. Explain the change to eligibility, annual contribution and net volume. Compare that with [the selection when there is no refill capacity](results/clinic_choices.csv).

## B. A vendor uses the fallback queue

1. Use [the source scripts](../../transfers/DH-02/inputs/bids.csv) and [documentary matrix](../../transfers/DH-02/inputs/evidence.csv). At a 90-day inclusive limit, explain each vendor’s status. What changes if the maximum age is 89 days? What changes at 30?
2. For 400 original tasks per year, suppose the script of 20 repeats 20 times. Calculate each qualifying bid’s annual failures and screen it against 40 fallback slots. Change the capacity to 300. Keep these operations separate from the evening exercise.
3. For a five-year term repeated twice, place setup and exit charges on a timeline from 0 to 10. Assume normal maintenance and 5% annual discounting. Use the [vendor ledger](results/vendor_ledger.csv) to confirm A’s ten-year present cost at $25 per fallback. Why should the scripted success rate receive no second score in this cost-only exercise?
4. With 300 slots, find the zero-fallback present costs for A and B. Divide their difference by the discounted difference in required fallback counts. What happens just above that unit price? Verify whether the same ordering holds with two-year terms.
5. Give a one-minute explanation of why processing every task and checking documentary eligibility come before choosing the cheaper bid. Identify one observation needed to replace the scripted failure assumption.
