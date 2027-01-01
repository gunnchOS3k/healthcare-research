# Lighting combinations
1. Explore. Compare the most expensive area with the area running longest.
2. Explain. Garage saves 80 × 35 watts or 2.8 kW. Over 4500 hours this saves 12600 kWh.
3. Reproduce. From energy run `python3 -B run.py lights-copy` and match FS-04.csv.
4. Guided rebuild. Encode each subset by summing its unique power-of-two IDs. Compute cost and energy independently. Filter by cost then sort. If totals look high check watts versus kilowatts.
5. Alone. Rebuild all four usage paths and three budgets.
6. Extend. Add a fixed mobilization fee for each nonempty set and compare feasibility.
7. Defend. What would evidence of lower utilization change?

Check yourself. What wins at 6500 with full hours? What if only garage hours halve? Are avoided charges net benefits?
