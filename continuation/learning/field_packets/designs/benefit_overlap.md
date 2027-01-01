## Aggregate weights and fictional service options

Use inputs/tracts.csv, a U.S. Census Bureau ACS 2020–2024 five-year B08201 household extract. Preserve unique GEO_IDs as text. Characters 10 through 14 counted from one identify Lake 18089, Porter 18127 and LaPorte 18091. E001 is all households and E002 is no vehicle available. Check 0 ≤ E002 ≤ E001. M fields give published 90% count margins. Retain zero household rows for audit and exclude them from assignment. Fix the point estimates for this exercise. Each unit of no-vehicle weight may count at most once.

The coordinates, roles, day and evening indicators and costs in inputs/partners.csv describe fictional hubs and options. A flag of one means open during that window. Existing hubs are assumed to serve their full modeled catchment. The exercise does not assert any actual partnership or ability to travel.

Calculate minutes as 10 plus 60 × 1.25 / 24 times the straight-line length in kilometers. Use 83 times the longitude difference for one axis and 111 times the latitude difference for the other. Keep full precision. At a cutoff include equality. Cross day and evening with cutoffs 20, 30 and 45 minutes. Exclude every tract reachable from an open existing hub before scoring candidate additions.

## Controls

Enumerate all subsets of open options including the empty set. Sum fixed cost in fictional dollars and label options in alphabetical order joined by plus signs. For each budget of 60,000, 90,000 and 120,000 restrict to affordable plans. With unlimited capacity separately maximize additional no-vehicle weight, additional total households, new no-vehicle weight per 10,000 cost units and the lowest county percentage of all no-vehicle weight covered after adding the plan to existing hubs. Score an empty plan’s per-cost yield as zero. Break ties by larger additional no-vehicle weight, lower cost and ascending label. Check the 90,000 scenario after removing any one selected option without refund. For the outage rule maximize worst remaining additional no-vehicle weight then nominal weight, lower cost and label.

## Limited assignment

The primary setting is day, 30 minutes, 90,000 and 3,000 slots per open option. Permit each tract’s eligible integer weight to split among reachable sites. Do not exceed any site cap or double count a unit. Find the greatest new assignable weight. Rank by that value, lower cost and ascending label. For comparison independently cap each site's incremental weight and sum those scores without checking whether assignment is possible. Evaluate the plan selected by that rule using a feasible assignment.

Scan every integer common cap from zero through the largest single open option’s incremental weight for each window and cutoff. Use all budgets. Record intervals of constant pairs of winners, disagreements, strict losses, the largest loss and its first cap, and retain ties.

Return to 3,000 slots for each setting. Remove one fifth of one candidate’s capacity at a time. Compare the old portfolio held fixed and the best new choice. Also choose in advance to maximize the lowest attainable assignment over no loss or one such interruption, breaking ties by higher nominal assignment, lower cost and label. In the primary setting alone, test every integer loss from one through 3,000 at each site in the winning nominal portfolio. Apply the loss to that site in every alternative. Record the first change under the tie rule and the first strict defeat separately. Costs stay fixed. No tested level has an assigned probability.
