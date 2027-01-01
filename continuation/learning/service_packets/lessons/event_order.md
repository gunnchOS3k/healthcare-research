## PE-02 · What changed before the exit clock?

1. **Predict.** Sketch one visit from the common day origin through exit. Predict how schedule changes could affect a queue-only measure.
2. **Read.** Use requests.csv. Arrival for ID i is 15 plus deviation plus 60 times the integer quotient of (i − 1) by ten for clusters, or 15 plus deviation plus six times (i − 1) for spacing. Days reset. One first-entry desk serves all arrivals.
3. **Trace.** Log two arrivals and one repeat through their review end. A repeat completes an eight-minute form after desk work. With duplication the same desk must then do reentry. Without it the form still takes time. Assign review work in readiness order to the first free reviewer.
4. **Rebuild the comparison.** Cross clusters or spacing with duplication on or off and two or three reviewers. Use ascending numeric IDs for ties. Sum actual waiting before each required desk or review start. Elapsed equals exit minus arrival. Preserve each day and the first day's full trace. Compare against clustered duplication at the same staffing.
5. **Work independently.** Implement all tie rules. Match only day and ID under each setting. For spacing alone keep duplication and staffing fixed. Split exit change into arrival, work, form and queue changes, preserving original repeat status. Compute group p95 within day before averaging days. Compare equal-weight matched day means and their sample standard errors.
6. **Challenge.** Force a fresh entry and a return ready at the same minute on a scratch day. Compare reversed priorities. Reconcile exit minus arrival against all intervals and show which visit IDs move.
7. **Defend.** Separate a shorter wait from an earlier exit and describe what the clock cannot tell you about preferences.

## HI-04 · Can competing updates be reconciled?

1. **Predict.** Identify the evidence needed to interpret the last delivered language as the latest correction.
2. **Read.** Use forms.csv. Visit is the event label. Intake and desk IDs are separate from it. Preserve blanks. Check both IDs and routes match and are present before release. Treat the confirmed field as a script reference only.
3. **Trace.** Choose a visit. Draw I, D and C as three cards. Swap two deliveries. For each order write the last payload, last nonblank payload and distinct nonblank values.
4. **Rebuild the comparison.** For each visit count two intake entries for ID and route plus one if intake language exists. Dual entry adds three desk entries and chooses desk language. Prefill keeps intake. Confirmation adds one review and one typed correction if different, selecting C. Test missing ID separately as a hold. Compare chosen values to C.
5. **Work independently.** For each order restriction in design.md enumerate independent orders for each visit. Test masked attribution before applying language rules. Under conflict hold, release the last nonblank value only if there is no disagreement. Record complete witnesses for extremes and keep missing, discrepant, policy-held and attribution-held rows distinct.
6. **Challenge.** Try a blank delivered last and two visits sharing an intake ID. Account for each visit exactly once. Check whether changing only order can change disposition.
7. **Defend.** Explain the difference between copying a reference and validating it independently. Identify the missing version or time evidence.
