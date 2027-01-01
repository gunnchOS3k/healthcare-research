# Overlapping demand
1. Explore. Identify simultaneous calls. Distinguish elapsed response from driving time.
2. Explain. A Hub token sent north at zero returns at minute 28 after eight each way and twelve stopped.
3. Reproduce. From preparedness run `python3 -B run.py zone-copy`. Compare OR-04.csv.
4. Guided rebuild. Track two next-free times. Compare departures after the call before breaking ties on drive. Recompute availability from actual departure. If later waits vanish, check the return leg.
5. Alone. Recreate twelve traces and locate the most delayed zone in each.
6. Extend. Shift a simultaneous request by a minute and compare the ranking.
7. Defend. Explain why a tiny tail sample cannot establish performance.

Check yourself. What is response for call three under two Hub tokens and ordinary travel? Which zone averages longest there with ascending IDs? Why does p90 equal the maximum?
