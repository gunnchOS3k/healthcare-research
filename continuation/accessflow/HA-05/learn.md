# HA-05 • A common workload

1. Explore. Select Week 1, Known. Compare Raw with 50% simple. Predict what a complex-heavy unit gains.
2. Explain. For A, 81 of 90 simple and 4 of 10 complex requests meet the administrative target. Raw performance is 85 of 100. A half-and-half score gives both classes the same weight.
3. Reproduce. From accessflow run `python3 -B run.py --output check`. Open check/HA-05.csv and filter Week 1. Confirm A's raw count before computing differences.
4. Guided rebuild. Create one subtotal per unit and class using a spreadsheet pivot table. Use timely divided by total minus unknown, enclosing the denominator in parentheses. Multiply simple and complex rates by their assigned shares, add and convert to percent. Check that both denominators are positive. Subtract B's percentage from A's. Never average weekly percentages without weights.
5. Independent. Use only the exercise and inputs for the next attempt. Save your formulas and target population.
6. Extend. Remove one week and compute the missing-outcome bounds again. Compare a 70% simple workload.
7. Defend. Propose a coding validation sample and a condition under which leaders should withhold a rank.

## Self-check
1. Which unit leads between A and B at week one under equal weights?
2. How does the four-week A minus B gap change at equal weights?
3. Can the missing outcomes reverse the standardized comparison?
