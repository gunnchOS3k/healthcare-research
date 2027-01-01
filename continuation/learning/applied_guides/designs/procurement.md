## SC-02 · Compare purchase timing

Use SC-02/orders.csv in day order. Each day starts with scheduled receipts, followed by need. Open with 20 generic units and close after day 84. Due gives the original quantity on an order day. Lose any unmet demand permanently. Keep outstanding shipments as pipeline even after the last day. Record inventory conservation, shortage days and total lost units separately.

On shock days delay A by 3, 7 or 14 days. B shares all flagged delays or none. In the control put 0, 20 or 35 units per order with B as a standing split. In the extension test 0 through 35 in steps of five under a standing split and three options. Standing splits apply every order with no mobilization delay. Options first commit B units at the start of each observable flagged day, never on a clean day. Under an option B mobilizes in 0, 3 or 7 days. B delay is the larger of mobilization and any shared delay. Reduce A by exactly the B quantity. Keep all other delivery dates fixed.

Commit 10 fictional dollars per A unit, 12 per B unit and 50 per positive B shipment even after the horizon. No initial option fee. Allow 1,000 beyond the all-A cost. Keep over-budget cases. Calculate changes from all A under matched shocks, ending stock and pipeline, commitment totals, permission under the cap and unused allowance as a possible total retainer, negative for a shortfall.

## SC-03 · Choose replacement years

Use SC-03/fleet.csv, costs.csv and terms.csv. In cart order A through H choose zero for keep or year 1 through 5 for a single replacement at that year's start. Pay purchase plus retirement then. There is no interim resale. Reset age to zero on replacement. Apply repair cost and downtime by beginning age at each year end. Add installation downtime once in the replacement year. Advance age, using the final age for resale at the end of year five. Discount immediate costs by elapsed years at the start of the year, service costs, lost hours valued in money and final resale at their respective year ends. Subtract resale. Capital caps apply to nominal purchase plus retirement only.

First compare keeping all versus replacing all at once in one year. Cross 0% or 5% annual discount, 0 or 60 dollars per lost hour and annual limits of 22,000 or 26,000. Use no installation downtime. Minimize permitted present cost, ties favor keep then earlier replacement.

Next allow individual replacement dates. Cross annual limits of 3,000, 6,000 or 12,000 with total five-year limits of 12,000, 18,000 or 24,000, hour values of 0 or 60 and installation outages of 0, 8 or 24 hours per replacement. Hold discount at 5%. Minimize exact present cost, then choose the earliest lexicographic A-to-H year tuple. Keep both limits, yearly capital ledger, each cart’s service costs, downtime, unused capital and difference from no replacement. Use exact arithmetic before display.

## SC-04 · Score bids

Use SC-04/bids.csv for the full year or last three months. Check one price per vendor and one row per month and vendor. Sum orders, known on-time deliveries and unknowns before dividing. Price points equal 100 times the cheapest offered unit price among all bids divided by that vendor's price. Delivery points equal 100 times credited on-time deliveries divided by orders. Apply delivery floors 85, 95 or 100 inclusively. Rank eligible vendors by (price points + weight × delivery points) / (1 + weight), highest first, then lower unit price, then alphabetical ID. Keep no eligible bid as a separate outcome.

For the controls treat unknowns as late or remove them from the denominator. Test weights 0.5, 1 and 2. Next retain every order in the denominator. Credit independently 0%, 50% or 100% of undocumented A and B deliveries as timely. Allow fractions in this policy test. Test weights 1 and 2. Separately enumerate whole timely counts from zero through the unknown totals by vendor, in ascending A then B order. Report combinations per possible winner and the first witness for each, including no eligible bid. Do not treat frequencies as probabilities.

Produce a local scorecard with both weights, floor margins and eligibility. Start with a full year, 85 floor and no unknown credit. Permit edits to scoring controls only. Prevent blank or out-of-range assumptions from yielding a ranking. Round score displays to six decimals after all choices.
