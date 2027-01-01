# Service floors

1. Explore. At 800 dollars and no teaching, change the floor from zero to one.
2. Explain. Opening C for one visit costs 150 dollars and takes three hours including setup. Two C visits take five hours.
3. Reproduce. In planning run `python3 -B run.py --output replay`. Inspect allocations.csv for one visit per district.
4. Guided rebuild. Make three columns containing all whole combinations up to capacity. Multiply visits by district costs and sum. Do the same for hours, adding setup once per active district. Filter for budget, time and floor before sorting.
5. Independent. Rebuild from the blank kit. Save the first infeasible case and reason.
6. Extend. Change the C setup assumption. Redraw the maximum visits against budget.
7. Defend. Propose a different tie rule and identify which district could lose.

## Self-check
1. What does one visit everywhere cost?
2. What does that floor sacrifice at 800 dollars?
3. Can more money always fix an infeasible choice?
