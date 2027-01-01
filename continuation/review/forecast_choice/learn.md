# Pick a rule before seeing the next block

Use the [original daily counts](../../../projects/AI-01/demand.csv) in a fresh private file. Leave the page, key and all computed tables closed until you save your own result.

1. **Explore.** A fictional service plans a day ahead. Predict whether choosing last month’s winner should beat a fixed rule. Name a reason demand might change.
2. **Explain.** Define the unit as an area on one date. Write the harm of predicting one too few and of predicting one too many. Set the first weight at two and the second at one. Why might these be wrong?
3. **Reproduce.** Use the first 63 dates for history. For Meadow on March 10 compare the same weekday a week earlier, the previous seven-day average and the mean of four prior matching weekdays. Compute each shortfall and excess separately.
4. **Rebuild with guidance.** For the fourth rule, rank lags 7, 14, …, 56 by how closely the week immediately before the lagged date matches the most recent seven-day total. Prefer the shorter lag on a tie. Average the three selected dates. Keep the target out of the calculation.
5. **Rebuild independently.** Repeat for each of 112 dates and four services. Do not round yet. Split the dates into consecutive groups of 28. Pick a single method for the next block by summing weighted errors over the last completed block. Break ties in the order above. Compare blocks two through four with always using four weekdays. Save both schedules and the difference.
6. **Extend.** Set the shortfall weight to one, then try a service group. For any pair subtract the two totals of excess and divide by the opposite difference in shortfall to find a tie. Explain what happens when the denominator is zero. Keep a record even if the order stays unchanged.
7. **Defend.** Deliver a two-minute recommendation. Explain the denominator, why a hindsight choice is unavailable and why a smaller average error might be unattractive. What would you measure before using this on a real service?

Score each step 0 for missing evidence, 1 for an incomplete or assisted attempt or 2 for a checkable independent explanation. Record all revisions separately. No assessment is inferred.
