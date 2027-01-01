# When do gaps matter?

1. Explore. Sort packet indices into report envelopes.
2. Explain. Losing positions 3 and 4 touches two different envelopes.
3. Reproduce. In transport run `python3 -B run.py --output replay`. Trace start 3.
4. Guided rebuild. Add the stride modulo twelve. Mark lost positions once. Tally retained positions by envelope. Keep all start labels even when their masks repeat.
5. Independent. Start from report.csv and the challenge alone.
6. Extend. Move one packet in each report into the next group and retest.
7. Defend. Explain how to choose a minimum before looking at outcomes.

## Self-check
1. How many complete reports after losing positions 3 and 4?
2. What fraction of three-loss subsets spare R1?
3. Does every-second loss help at minimum two with three losses?
