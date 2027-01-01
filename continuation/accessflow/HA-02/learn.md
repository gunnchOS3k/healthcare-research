# HA-02 • Four hours of extra coverage

1. Explore. Keep Extra at zero. Compare base with starts 2 and 3. Predict which protects the longest waits.
2. Explain. Use day 1. At hour 0 two priority and one routine arrive. With immediate relief both priority requests start. At hour 1 a new priority takes one slot and the oldest routine waits one hour before starting in the second.
3. Reproduce. From accessflow run `python3 -B run.py --output check`. Open check/events.csv. Filter day 1, Extra 0 and start 0. Subtract arrival from start and sum.
4. Guided rebuild. Draw columns for time, arrivals, each waiting list and each worker. Append new arrivals. Take one from priority if possible, otherwise routine. Repeat for active relief. Cross off started requests. Continue after hour 7 until none remain. Check arrivals equal starts. Sort each group's waits across days without averaging daily percentiles.
5. Independent. Start a new sheet using the blank kit. Save the first comparison and any failed checks before consulting the key.
6. Extend. Move the burst to hour 6. Predict which desk will have unused hours. Retain the original for comparison.
7. Defend. Design a competing threshold and explain who pays the price. Present the change with one contrasting day.

## Self-check
1. How many total hours are waited on day 1 with immediate relief and no surge?
2. Which start minimizes total wait without a surge and does it also minimize both tails?
3. How much does one relief option cost across the twelve days?
