# A short queue can conceal loss

1. Explore. Check availability and sizes.
2. Explain. At 120 bytes/s the first raw report takes five seconds to send.
3. Reproduce. In continuity run `python3 -B run.py --output replay`. Find drain.svg.
4. Guided rebuild. Track remaining space. For each survivor add offline wait to cumulative transmitted bytes divided by rate.
5. Independent. Recreate the tables using the challenge.
6. Extend. Keep the newest records first and check whose waiting times disappear.
7. Defend. Name a question a summary cannot answer.

## Self-check
1. Which raw items fit 1200 bytes?
2. How long does the first wait including transfer at 120 bytes/s?
3. How many summaries support raw inspection?
