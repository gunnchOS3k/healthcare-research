# PE-01 • Decide whose responses carry weight

1. Explore. Compare Wave 1 Equal Returns with Wave 1 Pooled Returns. Predict which site depends more on its larger responding unit.
2. Explain. Site A East records 81 favorable of 90 responses, or 90%. West records four of ten, or 40%. Giving the units equal weight means averaging these percentages.
3. Reproduce. Run `python3 -B run.py --output check` from outcomes. Compare return and invitation weights in check/representation.csv. Inspect the two Wave 1 rows labeled Returns.
4. Guided rebuild. Sum returns and favorable counts separately within each site. Divide the sums. For equal units average the two unit percentages instead. For a sensitivity cell add the site's assumed share times invitations minus returns, with the subtraction in parentheses. Divide by invitations. Recompute both site scores.
5. Independent. Close the guide and start from the challenge and raw counts. Show one tied or reversed comparison.
6. Extend. Give nonrespondents in the least represented unit a different assumed share. Test whether the ordering survives.
7. Defend. Propose an accessible feedback method and a rule for deciding which summaries to show the board.

## Self-check
1. What is the Wave 1 equal-unit gap?
2. Does pooling responses reverse it?
3. Across both waves, how much weight does A West lose when responses replace invitations?
