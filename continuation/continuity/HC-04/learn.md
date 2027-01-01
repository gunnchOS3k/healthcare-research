# The rural backup decision

1. Explore. Compare both profiles by hour.
2. Explain. A message at time zero waits three hours if first delivered at hour three.
3. Reproduce. In continuity run `python3 -B run.py --output replay` and compare profiles.
4. Guided rebuild. Tally message-hours by batch, pairing each scenario with the same primary service. Credit only newly timely messages. Charge all hours.
5. Independent. Rebuild the cost grid from demand.csv.
6. Extend. Introduce a restoration delay and revisit final-batch credit.
7. Defend. Identify the assumption most likely to change value for a remote site.

## Self-check
1. Which flat batch is timely without backup in three hours?
2. At rate eight with no lag, how many extra arrive in time?
3. What value exactly offsets a USD 20 hourly price plus setup?
