# Choosing a forecast before the next block

Private supplement to AI-01, 1 January 2027 UTC. Historical predictions, scores and earlier follow-ups were visible. This is a retrospective exercise in decision timing. No new observations, patient outcomes, preregistration, statistical inference, performance claims outside this calendar or journal text.

## Question

If a planning team chooses one forecasting rule for a 28-day block, what happens when a missed arrival is weighted more heavily than an excess prediction? Can a good score in one block carry over to the next? Use all four original methods. Do not train a new forecast or treat the four daily areas as independent replications.

## Before the replay

1. Rebuild each forecast from demand.csv using the original lag definitions and only prior days. Use 84ths of an arrival as integer units, the least common multiple of 1, 7, 4 and 3. Require all 1,792 forecast keys, targets, training end dates, volume classes and three-neighbor ties to match predictions.csv. Reconcile the original mean errors and area totals at reported precision.
2. Analyze all four areas, each of the two fixed volume groups and each individual area. One method applies to every area in the selected group, with one new choice before each block. Group error sums positive and negative parts over area-days separately. No offset across areas or days. Costs in abstract units are w times the positive deficit plus the positive excess. Show weights 1, 2, 3, 4 and 8. Weight 1 corresponds to the absolute error. Keep fractional forecasts. These are not costs in dollars, shifts or missed visits.
3. Primary display compares three matches with four prior weekdays in the pooled calendar. Primary selection exercise uses twice the weight on deficits, chooses using the most recent completed block and scores that choice on the following block. For a secondary rule choose using all completed blocks to date. Use the fixed order lag7, mean7, weekday4, neighbors3 on exact ties. The first block has no prior test block. Evaluate only blocks 2–4 for these policies. Compare with retaining four prior weekdays throughout those three blocks.
4. Report paired losses per area-day, number of changed choices, and the nonnegative gap from the minimum loss in each evaluation block. The minimum is a retrospective benchmark with future knowledge. Compare methods A and B using the exact crossing of their affine loss lines, distinguishing parallel and coincident lines. A crossing between two methods need not be a crossing on the best of all four.
5. Check the arithmetic separately on the exports, plus conservation, equal denominators, tie cases and a deliberate alteration of future scores. Earlier choices must remain unchanged. Show an example in which a lower average error alone cannot settle the planning question, if one exists. Save exact calculations and a fully local, accessible comparison with a practice exercise.
