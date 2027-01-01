# Count the shared tract once

Use the [incremental origin table](tables/incremental.csv). Each row is an aggregated tract. Options are fictional and already exclude the earlier baseline. This exercise has no individual records.

## Rebuild

1. Sum the no_vehicle column for rows whose options contain B, then separately for C. Find the rows containing both. Keep the full geographic identifier as text.
2. Split the weight into three groups. How much can reach only B within this pair, only C within this pair or both?
3. Give B and C 3,000 slots each. Try to assign every eligible unit once. Verify that neither capacity is exceeded. Compare with adding each site's separately capped score.
4. Compare B+C at cost 75,000 with A+C at cost 90,000. A can reach 3,901 units and shares none with C. Both plans fit a 90,000 limit. Which wins at the common capacity? Remove 43 slots from A, then 44. Break equal value by lower cost.
5. Repeat the B+C calculation with B capped at 2,900. Does subtracting the same 98 from the sum still work?

## Worked key

B's eligible weight is 3,055 and C's is 1,707. Tract 1400000US18089012300 accounts for 98 shared units. The three groups within the pair are 2,957 unique to B, 1,609 unique to C and 98 shared. Their sum is 4,664.

One valid assignment gives B its 2,957 unique units and 43 shared ones, reaching 3,000. C takes its 1,609 unique units and the other 55, reaching 1,664. Both together assign 4,664. The [computed witness](tables/witness.csv) contains that split. The independent-site sum would be 3,000 + 1,707 = 4,707. Only 43 of those exceed what can be assigned. Subtracting all 98 from 4,707 would also be wrong because the cap already removed 55 from B's uncapped 3,055.

A+C assigns 3,000 + 1,707 = 4,707. Removing 43 A slots makes that 4,664 and cheaper B+C wins on price. Removing 44 leaves 4,663, a strict loss. With B capped at 2,900 it can fill all slots outside the overlap. C can then use all 1,707. Their total is 4,607 and no overlap correction to that capped sum is needed.

## Oral defense

* What makes the integer split legitimate here? It is aggregate accounting constrained by a public estimate. It does not identify who could use either service.
* Would the assignment survive if every tract had to stay intact? The current model permits splitting. A decision with indivisible tracts would require a different optimization.
* Why is an interruption before commitment different from one discovered afterward? Knowing the affected site permits a different selection. A fixed commitment keeps the original sites and may have less usable capacity after a loss.
