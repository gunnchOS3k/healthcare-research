## Limited review opportunities

Choose ten tracts per frame. At each chosen tract allocate up to c opportunities to arbitrary units selected uniformly without replacement from the estimated N. No advance knowledge of X status is available. Evaluate the expected number of X units reviewed as min(c,N) × X/N. By default unused opportunities expire within their own tract. Compare with a targeted ranking by min(c,X), which assumes advance knowledge. Score that chosen list under the same arbitrary review criterion as the others.

At fixed point estimates test every integer c from one through the largest N in each frame. Find intervals of identical optimal membership. Compare the optimum with the X count, X share and original lists. Report the first and last strictly worse cap for each rule, number of worse caps and any equal totals with different membership. At c = 1, 25, 50, 100, 250, 500, 1,000, 2,000, 5,000 and the frame maximum, add the targeted comparator. At caps beyond the maximum, all units fit. For each list record expected total, loss from optimum, unused opportunities and replacements from the optimum. As a sensitivity pool 10c opportunities within that same list, allow transfers and maximize expected units up to N per tract. Report pooled value and unused capacity.

## Denominator stress

Fix c = 100 and ten places. Test three cases, point values, nested quarter width with fixed N, and nested quarter width with a varying positive N. Verify the three N margins agree. In the last case scan every common integer N within floor(M001 / 4) of its point value, subject to N ≥ 1. Keep point-based eligibility. Reapply all component bands around the original published component estimates with each new N. Skip infeasible sizes and flag any tract with no feasible size. For each tract record the number of feasible sizes and the smallest and largest attainable expected values with their N and X. Break endpoint ties by minimizing the tuple (value,N,X) for the lower and maximizing it for the upper.

Compare the fixed X share, X count and original lists with a minimax expected-value list. Report maximum regret, point loss versus the best point list and replacements relative to the share list. Compute the attainable range of count-list minus share-list expected totals with one common setting per tract. Cancel shared areas.

## County commitments

Only in Northwest Indiana, use c = 100 and ten places at the point estimates. Enumerate all integer splits across Lake, LaPorte and Porter and keep the highest point values per county. For each common minimum from zero through three tracts per county, select the feasible split maximizing expected units, breaking ties by earliest sorted ID tuple. Save the list, split, point cost and swaps from the unconstrained choice. Apply the varying-N intervals to those same lists. Report the smallest and largest possible change, constrained minus unconstrained. These rules are hypothetical.
