# A short denominator check

Start with [the six published numbers](figures.csv) and the earlier [fictional summary](../reading_e02/results/metrics.csv). Work without the answer key or outputs.

1. Convert the stored rates to percentages. Draw both rounding intervals for ETPC using half a hundredth of a percentage point.
2. If 100 sends include 4 losses and each other send arrives once, contrast the loss fraction per send with losses divided by receipts. Apply the same operation to 3.75%.
3. Test whether a single multiplier could change the ETPC denominator as required while leaving the constant-power rate unchanged. Keep each method's loss count fixed.
4. Try an illustrative denominator of 1,814. Find an integer loss count for each printed percentage. Explain why this cannot recover an observed count.
5. Select Burst, grace 12, four hidden notices, failed last opportunity, oldest and certified. In each frame there are twelve positions, four initial losses, three reports and two possible retries. Reconstruct failed attempts per actual retry and per total attempt.
6. A successful retry restores one distinct missing position. Use attempts minus failed attempts for that count. Separately compute complete reports using initial totals and rescues. Compare the two rankings.
7. Defend a decision on using a published packet percentage to choose a report recovery rule. Identify the minimum evidence still needed.

[Open the key after attempting all seven steps](answers.md).
