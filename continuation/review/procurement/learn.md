# Independent practice · Procurement

Start with the [five fictional input files](results/inputs.zip) and [rules](design.md). Use a blank spreadsheet or your own script. Keep three separate working folders. Save a prediction before opening the completed workbook, the result tables or the key. An independent run, oral response and assessor sign-off are still outstanding.

## SC-02 · Delivery timing

1. **Frame the decision.** Define one shortage day and one lost unit. Predict whether the two measures must change together.
2. **Inspect the input.** Sort orders by day. Check 84 consecutive days, 12 orders and the four flagged dates. Build a line for each consignment including freight.
3. **Trace one order.** Set A delay to seven days, shared to zero and option mobilization to three. Switch 35 units per flag. Calculate the dates and charge for day 8.
4. **Build the ledger.** Start with 20 units. Receive today's orders before requests. Fill up to available stock, discard the rest of the demand and carry the closing balance. Reconcile orders placed less receipts to pending units every day. Rebuild all-A and the standing split first.
5. **Stress the rule.** Hold the 35-unit option and delay fixed. Compare zero, three and seven days of activation. Record days of shortage, units lost, expense above all A and maximum affordable retainer. Repeat with shared disruption.
6. **Reconstruct without prompts.** Restart from orders.csv. Create all 192 comparisons and 12 cost lines per comparison. Demonstrate why excluding deliveries after day 84 understates commitments.
7. **Defend the decision.** Explain to a budget chair how identical incremental spending can produce different service and what a supplier would need to demonstrate about the timing assumption.

## SC-03 · Replacement timing

1. **Frame the decision.** Draw two columns for capital authorization and discounted cost. Identify every item in each.
2. **Inspect the input.** Join the eight cart ages to costs and terms. Ensure the oldest retained cart has a final resale lookup. Distinguish service age from year-end age.
3. **Trace a cart.** For H replaced in year 1, use $60 per hour, 24 hours to install and 5% discounting. Compute the first-year present cost and the year-5 resale age.
4. **Build schedules.** For each cart evaluate years 0 through 5. Zero means keep. First test all carts with the same decision. Then start with five empty year counters, assign one cart at a time and drop candidates that exceed either cap. For identical counters retain only the cheapest prefix and resolve ties in cart order.
5. **Stress the rule.** Set the annual limit to $6,000, total to $18,000 and hourly value to $60. Change installation from 8 to 24 hours. Record schedule, total cost, downtime and unused authority.
6. **Reconstruct independently.** Rebuild the 54 decisions and 270 annual totals. Check each against five annual sums from the cart ledger. For A, E and H enumerate all choices at a one-cart annual limit and two-cart total. Compare with your optimization.
7. **Defend the decision.** Explain why two carts of the same age might need a tie rule and why a low present cost does not establish cash savings or availability.

## SC-04 · Incomplete performance evidence

1. **Frame the decision.** State the delivery floor, tie order and treatment of missing records before inspecting scores. Predict the effect of double weighting.
2. **Inspect the input.** Verify a row for every vendor and month. Sum scheduled, timely and unknown deliveries by vendor, then derive known late deliveries. Compare annual and last-quarter denominators.
3. **Trace a vendor.** Calculate B’s annual price points, conservative delivery score and equal-weight score. Keep unrounded numbers through selection. Compare with C.
4. **Build a scorecard.** Use separate timely-credit shares for A and B without changing ordered totals. Apply the floor inclusively. Rank only qualifying offers. Add a no-eligible outcome. Rebuild the two original missing-evidence conventions separately.
5. **Stress the rule.** Set the window to 12, floor to 85% and credit to zero. Double delivery weight. Increment B’s timely count by one until the ranking switches. Repeat at a 95% floor.
6. **Reconstruct independently.** Generate all 108 scoring comparisons. Then count all whole-record pairs for each window, floor and weight. Compare your results with the workbook. For an exact count enter a fraction such as `=14/22` as B’s credit. Test a 100% floor and a blank control.
7. **Defend the decision.** Explain why an unresolved record is different from a verified late delivery and why the count of scenarios favoring a vendor cannot be quoted as its chance of winning.

Retain the untouched inputs, your working copy, a discrepancy note and a two-minute explanation per study. Check the [worked key](answers.md) only after finishing your own attempt.
