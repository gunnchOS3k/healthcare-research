## Compare protected lists

Reconcile the earlier Northwest digital extracts in inputs/northwest_devices.csv and inputs/northwest_cross.csv against the corresponding rows and every common B28 field. The latter holds B28003. No cross-file join by row position or geographic name.

Hold N fixed. Cross widths 0, 1/4, 1/2 and 1 with two models. In the basic model constrain only B28001 line 11, B28002 line 4 and B28003 line 4. Keep the four derived cells nonnegative using T = N − D. In the nested model include the full set of constraints above. At each combination find attainable integer minimum and maximum X for each positive tract.

Score the decision on either X or min(100,X). The second objective assumes perfect targeting. Apply the same transformation to interval endpoints and point values. Use k = 5, 10 or 20 in each frame. Compare seven fixed rankings from published values, namely the original score plus counts and shares for each of D, H and X. Even when scoring capped values, these fixed rankings use their original uncapped criteria. Add the minimax list under the chosen scoring objective.

Report point total, point loss versus the top X counts, minimum and maximum list totals, maximum regret, excess over the smallest achievable regret and number of replacements from the X count list. The focus is k = 10, nested quarter width, uncapped X. Preserve the competing list and tract contributions to regret there. Compare the point count list and the minimax list in each frame separately.
