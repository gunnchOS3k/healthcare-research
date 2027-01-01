# How to audit the two decisions

## 1. What changes when one gap also qualifies?

Work within one tract of N estimated households. Rows are computer present or absent. Columns are broadband subscription, dial-up only and no subscription. The row with a computer has counts C, W, Z. Subtract it from the three column totals G, Q, V to obtain the other row. All entries must be nonnegative and the row total without a computer must agree with both D lines. The count missing both is X = Q − W + V − Z. The count missing either is U = N − C. Hence X + U = D + N − G.

In the stress model, constrain each retained component by its reported margin divided by four, rounded down, respecting zero and N. V is the sum of two bounded components whose possible integer sums form an interval. The flow calculation starts with the printed feasible table. The two rows receive their totals from a common source and send to three column nodes whose totals reach a common sink. Split the two non-broadband cells of the no-computer row through one intermediate node. The entering amount is X. The computer-to-broadband arc is C.

To increase one target arc, send as much as possible back from its end to its start along other arcs, subject to their remaining capacities and any allowable reversals. Each return path completes a circulation that preserves every balance. Conversely any alternative feasible table with a higher target gives such a return flow after removing that arc. Once no additional path exists, no feasible larger value remains. Reverse directions for the minimum. Bounds and updates are integers. U decreases when C increases. X and U extremes need not be attainable together.

[Second calculation](verify.py) enumerates A = W + Z. At a fixed A, constrain W by both component bands and W ≤ Q, Z ≤ V. Write the remaining endpoints of W as left and right. The minimum possible Q + V is the largest of A, Qlow + Vlow, left + Vlow and Qlow + A − right, before intersecting with the G band. This follows by minimizing max(W,Qlow) + max(A−W,Vlow) along the interval. Intersect D with N − A − C. Then impose X = Q + V − A between zero and D, and U = A + D. The test also exhausts the component combinations of the existing 40-household estimate.

## 2. Why two losses suffice

At most 100 review opportunities fit per tract. For task J on tract i, its score is min(100,Nᵢ) × Jᵢ/Nᵢ. This is an expected qualifying count under equal opportunity within each tract and no repeat selection. It is neither a draw nor an observed response. The scoring rule gives one unit for a household lacking both, zero for neither and an unknown common credit between zero and one for exactly one missing resource.

With counts, fixed list and rival fixed, the rival's advantage is linear in this last credit. Its maximum occurs at zero or one. Maximizing across rivals and all feasible counts leaves the larger of the two worst losses. Taking the two worst cases separately is legitimate, even when each requires different component values. No independent variation between outcomes inside a tract is assumed.

For one task, set each chosen tract low and each omitted tract high. Shared choices cancel in the difference against any rival. Thus these choices maximize all rivals' advantages together if the tracts can vary independently. Select the ten largest adverse scores and subtract the adverse score of the fixed ten. The independent check instead pairs the largest omitted highs against the smallest chosen lows, adding only positive gains.

## 3. Why a better fixed ten cannot be found here

For any scores y, their largest k sum to the minimum over t of k × t plus the sum of positive excesses above t. A kth-largest score is a minimizing threshold. Starting from all highs, at most k high entries change to lows. Thus the final kth score is at most the original kth high and at least the original 2kth high when that exists. Test every endpoint in this range for each task. This restriction needs no distributional assumptions.

At threshold t let the baseline be k × t plus the sum of all positive high excesses. Choosing an item with endpoints l and h reduces that expression for regret by

    l + max(0, h − t) − max(0, l − t).

For a fixed selection the two thresholds may be minimized independently. Search every threshold pair, minimizing the larger residual loss, then their sum, then sorted geographic IDs. For each pair retain attainable benefit pairs by number of items used. For equal cardinality a pair dominated on both axes, strictly on at least one, cannot improve upon its dominator after adding identical later items. Equal pairs retain the smaller identifier tuple. An item strictly dominated by at least k other items can be skipped. Any k-item choice containing it leaves at least one such replacement available. This provides an exact finite solution. Integer scaling uses the least common multiple of positive denominators, with no sorting of rounded scores.

The verifier independently checks for strict improvement on the primary objective. It searches subsets by total possible gain, bounding the remaining contribution for each task separately and at three positive weight combinations. A branch is cut only if at least one required strict bound cannot be achieved. Both solvers share the threshold identity. Exhaustive small examples check the identity and tie rules directly against every subset and extreme choice. [Verification log](checks.txt).
