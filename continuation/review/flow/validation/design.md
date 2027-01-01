# HA-01 / A02 · Opening conditions, local design 1

Written after seeing prior results and before running this extension. This is a falsification attempt using fictional arrivals. The original primary result stands separately. The local fingerprint is a change detector and carries no external registration claim.

## Question and prior knowledge

At usual demand and 80% uniform observation duration, the earlier choice was close to zero with opposite signs under two weighting rules. Does the daily comparison move outside its three-minute teaching band if the opening changes? Include three context checks, the original primary usual uniform 100%, and 125% demand at 80% duration for uniform and two-point observation times. Retain the uncertainty in every cell. No adaptive tuning, optional stopping or pooling across conditions.

## Verification gate

Build an independent, continuous-time event calendar with explicit waiting lists. Replay both extra-resource arms of the four conditions for historical days 1–900, reconstructing the historical request stream at full precision from its documented seed and draw order. Compare visit, departure and remaining counts exactly and all other published daily measures to within 0.00000051 of saved six-place output. Require all days exactly once. No estimates from a failed replay. Check analytical cases including ties, a simultaneous batch, a transfer-order crossover, strict tail and close boundaries.

## Synthetic holdout

Use fresh days 1–900. For day d seed four separate Python Random streams with 2027010100 + 4d + s, for s=0,1,2,3 in order of block counts, conditional arrival times, intake and observation. Reuse across conditions and arms. For each of the original three blocks draw a Poisson count (product of uniforms until at most exp(−expected count)), then sorted uniform times in the block. Assign intake and observation draws by ascending arrival rank. Keep the original block rates, durations, ten-minute turnover and resource contract through drain. These are new random draws from the assumed process, with no held-out site data.

Cross two opening queues with three opening occupancy levels. Move zero or the first six requests (all if fewer) to time zero, with the same ID and service durations. This compresses the early schedule without adding visits. Separately occupy zero, three or six existing bays at time zero, all with 50 minutes remaining plus ten minutes of turnover. The extra bay in the bay arm is always available at opening. Count carry-in work only as unavailable capacity, outside the new-arrival outcomes. The synchronized release at minute 60 is a stress case. No additional prior-day queue, abandonment, breaks, warm-up or repeated-day process. Serve arrivals by arrival time then ID and transfers by intake finish then ID. Each day accepts arrivals before minute 480 and drains completely.

## Analysis

For each of 24 settings retain 900 paired days. Report the mean of daily bay minus desk contrasts in total wait per visit (minutes in the two queues) and percentage of visits waiting strictly over 60 minutes (percentage points). Empty days contribute zero. Report descriptive mean overrun per arm, minutes after 600 to final bay reset. For each of the 20 nondefault openings also subtract the matching empty-opening contrast within day before computing the mean and error. Keep the daily records.

Use the sample standard deviation divided by 30 as Monte Carlo standard error. Use normal critical value Φ⁻¹(1−0.05/(2 × 88)) for all 48 level and 40 change intervals, a conservative approximate simultaneous simulation screen. Apply the three-minute rule only to levels. Upper limit below −3 favors bay, lower above +3 favors desk, both limits within [−3,3] indicate within-band, otherwise unresolved. Flag opposing long waits for a bay choice if their lower limit exceeds +2 points or for a desk choice if their upper limit falls below −2 points. No clinical or administrative implementation inference. Preserve all null and contrary outcomes.
