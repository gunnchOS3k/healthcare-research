# Independent reconstruction · Two separate questions

Keep separate worksheets. Use [the answer key](answers.md) after recording your own predictions. These exercises use unrelated fictional inputs.

## Motion worksheet · WR-01

1. Draw five ticks numbered 0 through 4. Only the first and last speeds are observed, each at 10 degrees per second. The change between neighboring ticks can be at most 3 degrees per second. Speeds cannot be negative.
2. From each observed point, add three per tick of distance. For each unknown point take the smaller of the two ceilings. Can the peak exceed 14? Must it exceed 14?
3. Subtract three per tick instead, choosing the larger floor at each point and enforcing zero as a minimum. Confirm both resulting paths match the endpoints and respect the change limit.
4. Now hide samples 80–119 in the [pulse trace](../../../projects/WR-01/traces.csv). Compute each retained magnitude as the square root of wx² + wy² + wz². Use 45 per tick as the change limit. Compute the lower peak and the upper peak from the neighboring samples at 79 and 120. Recheck using the largest retained slope per tick.
5. Compare to the [completed table](results/WR_example.csv). Explain aloud why a smaller interval can miss the actual peak. Could a valid sample bound establish the maximum between ticks?

## Message worksheet · HI-03

1. Open [device A, minute 1](../../../projects/HI-03/clean.csv). Keep sequence IDs 0–9 except 2 and 4. Record the remaining eight IDs in order. Include the measured zero.
2. Imagine two source ledgers. In one, every delivered value agrees. In the other, the source for sequence 7 is 20.1 degrees per second while the delivered record remains 19.1. Do any visible IDs, timestamps, values or units differ between these views?
3. Eight agreeing values are required. Count qualifying slots under each source ledger. Check the first four retained slots against each ledger, then all eight. Which results differ?
4. Enumerate eight possible positions for a single discrepancy. Count how many escape the first four checks. Multiply by 45 omission pairs and 48 source windows. Why is that count a property of the experiment rather than an estimated real-world rate?
5. Defend the decision. State what a second independent record contributes and why a stricter unit rule cannot substitute for it.
