# Could the prediction exist on time?

1. Explore future versus timely scores. Inspect the available flag before accepting any score.
2. For day one record 1 the later field arrives on day 32. It cannot inform a day-one decision.
3. Group training records by band. Band zero gives 0.10 after smoothing. A no-event row contributes 0.01 squared error.
4. Join frozen rates to test rows. Compare averages within each populated bin. Weight absolute gaps by row count. If signs cancel, check that absolute values precede aggregation.
5. Rebuild from challenge.md and events.csv.
6. Replace all test flags. Verify that timely estimates remain fixed.
7. Defend a feature availability rule and a plan for drift.

Checks. Is the flag available? Which days buffer training? Does doubling the bins alter squared error?
