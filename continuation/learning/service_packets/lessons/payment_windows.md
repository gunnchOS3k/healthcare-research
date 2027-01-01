## HF-03 · What is still collectible by each deadline?

1. **Predict.** Distinguish a claim's age from a common calendar date. Sketch denial, filing, decision and possible payment.
2. **Read.** Use denied.csv. Day is denial day and amount is face value. Hide delay and success when prioritizing. Only on filing start that claim's fixed decision delay. Success 1 pays full amount after the lag. Failure 0 closes unpaid on decision.
3. **Trace.** Place day-one arrivals into three slots. Carry waiting records into day two. Mark each claim's own age-60 day as denial day plus 60.
4. **Rebuild the comparison.** Without expiration try both daily capacities, oldest and greatest-value rules, and both payment lags. Keep filing through drain. Count amounts unfiled, awaiting decision, approved unpaid, failed and collected at own age 60. Use inclusive boundaries. Compare own age 90 to calendar day 90.
5. **Work independently.** Add the three filing limits and guard ordering from design.md. Apply expiration only after that day's filing. Keep all claims in each denominator. Record unpaid dollars by group and explain any difference between ultimate receipt and earlier cash.
6. **Challenge.** Test filing on the last permitted day and payment exactly at the snapshot. Reconcile the dollar partition to all denied dollars and check your ranking never used success.
7. **Defend.** Explain how a cash-timing change differs from foregone receipts. No real claim or filing right is assessed.

## HF-04 · Can the plan be paid for when due?

1. **Predict.** Draw annual and quarterly authorization lines. Predict how first-use charges affect feasibility.
2. **Read.** Use bookings.csv. Both means both channels are available. Phone means calls only. Neither is unreachable. Scale multiplies all counts including misses. Contact costs are $0.50 per text and $2 per call plus annual first-use charges from design.md.
3. **Trace.** Calculate gross cost and expected gain in month one for each action. Charge every selected booking. Only missed bookings can yield an additional visit. Label which channels are now active.
4. **Rebuild the comparison.** For each scale and response compare no outreach, text to all both-channel bookings and calls to both reachable groups, month after month. Compare annual gross cost to each budget. Keep baseline attended, missed unreachable, gain, cost per extra and incremental ratio of calls over text.
5. **Work independently.** Follow design.md from month to month. Preserve activation flags, covered phone-only months, gross cost, cumulative gain and monthly action codes. Discard paths over appropriations at any step. Select the best surviving sequence at each minimum coverage level or record infeasibility.
6. **Challenge.** Enumerate all actions on two months and compare with your reduced search. Check a setup charged only once, a null effect and a plan fitting annual funds but requiring an interim balance check.
7. **Defend.** Explain what the chosen response assumptions permit you to say about cost, coverage and uncertainty.

## VC-02 · How much cash survives reconciliation?

1. **Predict.** Draw separate clocks for fees, service spending and settlement. Which amounts can change before month 15?
2. **Read.** Use network.csv. Annual savings equal summed benchmark less service spending. Fees are separate receipts. Pay whole dollars of annual coordination cost evenly rounded down in months 1–12, adding the remainder in December. Collect each month's member fee one month later.
3. **Trace.** Start at $20,000. Record expense before receipts each month through month 15. Check both the after-expense and closing balance. Net arrangement margin equals total fees plus signed settlement less annual coordination outlay.
4. **Rebuild the comparison.** Cross added service spending $0 or $10 per member-month, gates $50,000 or $100,000, upside 25% or 50%, downside 0% or 25%, fee $0 or $1 per member-month, annual outlay $40,000 or $60,000, and full settlement in month 12 or 15. Share all positive savings if the gate is met. Apply the downside rate to signed negative savings.
5. **Work independently.** For the new design use original spending before the signed revision. Apply the whole or excess rule, hold back the stated fraction, then settle against what actually went out. Find minimum whole-dollar nonnegative savings for coverage, and original savings less that minimum as headroom. Keep affordability and timing separate.
6. **Challenge.** Test equality at the gate and one dollar below. Reconcile final balance to opening funds plus signed margin for every holdback.
7. **Defend.** Explain why an interim surplus alone cannot establish that the arrangement covers its costs.
