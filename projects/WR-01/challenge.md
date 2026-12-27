# WR-01 · Independent feature audit

Use this brief and only traces.csv, rotations.csv and masks.csv. Start in a blank folder. Rebuild the analysis from scratch, retain your calculations and prepare a one-page decision memo with a limitations card. Treat all data as synthetic.

## Inputs

There are three motions, each sampled at 50 Hz for four seconds. Require original sample indices 0 through 199 once each per motion, milliseconds equal to 20 times index and finite numeric components. Acceleration columns ax, ay and az exclude gravity and use m/s². Gyroscope columns wx, wy and wz use degrees per second. Analyze the channels separately.

Each frame has a first affected index and nine coefficients. Use abc, def and ghi as successive rows of a matrix multiplying a column vector. Each output component equals that row's dot product with the input. Preserve earlier indices unchanged. Check unit row lengths, pairwise perpendicular rows and determinant +1 within 0.000000001. The determinant is a(ei − fh) − b(di − fg) + c(dh − eg), with adjacent letters indicating multiplication.

Each mask lists original indices to delete, separated by spaces. Seed zero has an empty list. Twenty other seeds have a scattered deletion and a separate contiguous deletion of exactly 40 distinct in-range indices. Apply the same frame and mask to both channels and every motion. Preserve original sample indices throughout.

## Calculations

1. For every motion, channel, frame and mask report retained samples, pairs of retained indices one apart and four features. Compute x RMS as the square root of mean squared first component. Vector RMS uses mean squared length, where squared length is x² + y² + z². Peak is the largest length. Step RMS uses mean squared length of the vector difference between adjacent retained indices one apart. Never bridge gaps, interpolate or fill with zero. Reject empty signals and leave step RMS undefined without adjacent pairs.
2. Compare each feature with its own value on the intact native signal of that motion and channel. Save absolute percentage change as 100 times absolute difference divided by absolute reference. Undefined features or zero references yield a blank. Do not round intermediate values.
3. Pool masks within each motion, channel, frame, loss type and feature. Report trial count, defined count, median, nearest-rank 90th percentile and largest change. For n defined values, take rank ceiling of 0.90 times n counting from one. An empty set of defined errors gives blank summaries.
4. Produce three tables of feature records, individual comparisons and grouped summaries. Compare within 0.0001. Check fixed rotations with a common mask. Rank pulse angular velocity features by median and worst error under quarter-turn burst loss. Explain a case where changing only the frame creates an apparent discontinuity.

## Unfamiliar transfer

Use four consecutive vectors (3, 4, 0), (3, 4, 0), (0, 0, 12), (3, 4, 0). All four belong to one new trace. Compute intact native features. Next apply a quarter turn (x, y, z) to (−y, x, z) beginning at index 2 and delete index 2. Report surviving pair count, all four features and their absolute percentage changes against the full native reference. Compare against a mistaken calculation that joins the surviving samples across the gap. What would happen to the step feature if only indices 0 and 3 survived? Explain what cannot be inferred about a person's movement.
