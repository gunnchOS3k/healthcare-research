# Answer key · Where were the two errors?

**Direction.** Negative means less waiting with checking. An increment changes the difference between strategies on that day. It is not a person's wait. With two errors uniformly assigned, the four increments sum to zero and the expected difference remains −0.10 minute.

**By hand.** Use −0.10 + (first increment + second increment) / 4. A and D cancel, yielding −0.10 minute or −6 seconds.

| Faulty displays | Difference in minutes |
|---|---:|
| A, B | −0.85 |
| A, C | −0.35 |
| A, D | −0.10 |
| B, C | −0.10 |
| B, D | +0.15 |
| C, D | +0.65 |

Swapping a selected smaller increment for an unselected larger one increases the result. The two largest therefore give the upper limit. With three wrong reports the extremes are −0.60 and +0.40 minute. The sign is still uncertain.

**Full data.** Subtract vs_direct_p0 from vs_direct_p1 by draw. Rank all 1,024 differences. Add the sum of either extreme half divided by 1,024 to the mean of vs_direct_p0. Each input already averages all six states. A second division by six would be wrong. Recover −0.587780 and +0.389783 minute, about −35.27 and +23.39 seconds. The [occupancy-specific increments](results/patterns.csv) instead use individual states. Their sum must be divided by 6,144.

**Defense.** Give one point for each of the following. Name both strategies, state the error denominator, distinguish the two extreme assignments from frequencies, identify a drawback of a mean-only decision and describe what new evidence would change the recommendation. A learner who needs prompting should retry with the 75% row and a fresh explanation. This rubric records no personal score.

At 75% with the same erroneous draw IDs, the two endpoints in [the main table](results/bounds.csv) are −0.547289 and +0.293225 minute, about −32.84 and +17.59 seconds. That range also straddles zero. The numerical similarity to any small example would be coincidental.
