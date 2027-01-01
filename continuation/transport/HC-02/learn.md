# Booking recovery

1. Explore. Separate per-minute rates from block counts.
2. Explain. Thirty minutes at midday creates 30 pending corrections.
3. Reproduce. In transport run `python3 -B run.py --output replay`. Check timeline.csv.
4. Guided rebuild. Start a balance at restart. Subtract capacity after adding arrivals and stop the balance at zero. For remaining work divide by sustained spare capacity and round up.
5. Independent. Build a shift comparison using the challenge.
6. Extend. Repeat with reduced incoming requests for the second half hour.
7. Defend. Describe a fair way to prioritize older corrections.

## Self-check
1. What is pending at shift change after 30 minutes offline?
2. At rate 15 and full penalty, how many remain after six blocks?
3. What happens with rate ten?
