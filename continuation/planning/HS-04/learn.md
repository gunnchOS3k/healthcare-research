# Partnership coverage

1. Explore. At 750 compare the two end cutoffs.
2. Explain. The interval 17 to 20 contains three one-hour slots starting at 17, 18 and 19.
3. Reproduce. From planning run `python3 -B run.py --output replay`. Look up Bridge+East in offers.csv.
4. Guided rebuild. Draw columns by hour and rows by weekday and zone. Mark existing hours, then each offered slot. Count only previously empty cells once across partners. Compare the priority subtotal.
5. Independent. Rebuild from both input files without seeing the key.
6. Extend. Remove the final two hours and inspect the priority map.
7. Defend. Write a rule for excluding unconfirmed coverage. Explain who verifies transport.

## Self-check
1. How many new East hours at end 21?
2. Why does Bridge+East add fewer than their gross hours?
3. Does adding West matter under both cutoffs?
