## HS-02 · Would the evening offer meet its obligations?

1. **Predict.** Decide what resource is lost when an existing daytime booking is moved. Predict what must remain payable in a closure.
2. **Read.** In appointments.csv order by week then position. A switch is a move from an attended daytime visit. A booked switch vacates that place regardless of evening attendance. A refill restores one separate attended daytime visit. Hide attend and can_refill while offering places.
3. **Trace.** Book week one twice, first skipping switches and then permitting them. Count moves before opening attendance. Subtract unrefilled moves from evening attendances for net added visits. Repeat with no refills and with all flagged refills.
4. **Rebuild the comparison.** Cross those two switch and refill extremes with both receipt and fixed price levels. Sum week contributions within the supplied months and charge the fee once per month. Compute the least whole constant weekly attendances needed to cover 12 fees with zero displacement. Test against weekly capacity.
5. **Work independently.** Run all caps and one-closure scenarios in design.md. Subtract the closed week's evening contribution once. Rebuild the monthly cash path from zero. Check the worst year and worst cash need separately. Solve the minimum whole receipt across closures and document any held policies.
6. **Challenge.** Force a no-show on the last booked place in a scratch week. Compare closing a four-week and a five-week month one week at a time. Account for every switch exactly once.
7. **Defend.** Recommend a conditional policy or hold. Name the missing evidence about attendance, refill cost and cash access.

## DH-02 · Which offers remain comparable?

1. **Predict.** Identify a reason a low sticker price might be insufficient for equal completed work.
2. **Read.** Join bids.csv to evidence.csv. Require one privacy, support and exit row per bid, promise yes, distinct nonblank artifact, review verified and age no greater than the cap. Reject duplicate artifacts or missing rows as fixture errors. A blank artifact fails its check.
3. **Trace.** At one term and age cap write the setup at time zero, annual payments and final exit for two offers. Divide year t amounts by 1.05 raised to t. Repeat the checklist separately from pricing.
4. **Rebuild the comparison.** For one term of two or five years, cross both maintenance multipliers, the three ages and price weights 0%, 25%, 50%, 75%, 100%. Price points equal max(0,100 − present cost/1200). Ease equals the scripted success percentage. Maximize their weighted average, using residual weight on ease, then prefer lower cost and alphabetical ID. Report with and without documentary gates.
5. **Work independently.** For the ten-year design keep setup and exit at every renewal boundary. Repeat the script failure proportion at each annual volume. Apply capacity and evidence gates, then rank by present cost alone. Solve equality of the two cost lines where requested.
6. **Challenge.** Try an age exactly at the cutoff and a fallback count one over capacity. Check a no-selection path and the treatment of the last exit.
7. **Defend.** Explain how you would test renewal assumptions and actual throughput without claiming scripted success measures reliability.
