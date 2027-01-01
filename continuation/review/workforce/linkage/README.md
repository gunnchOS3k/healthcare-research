# HW-01 · Would one more total settle the question?

**Private teaching exercise.** Start with [the four synthetic groups](../../../../projects/HW-01/cohorts.csv). Of 1,000 staff, 65 leave. There are 271 affirmative responses and 225 unanswered items. The number with an affirmative classification after hypothetically resolving every missing response can range from 271 to 496. The source gives no joint count with departures. Treat these binary classifications as fictional. This exercise neither measures burnout nor estimates effects on retention.

## Rebuild the decision

1. Hide the answer below. Draw a table with rows for affirmative and other, and columns for exits and remaining. Write K for the total in the first row and J for exits in that row. The four cells are J, K − J, 65 − J and 935 − K + J.
2. Subtract (65 − J) / (1,000 − K) from J / K. Multiply by 100 for percentage points. The sign is the sign of 1,000 J − 65 K. Hold K at any [fixed total](results/totals.csv). Both zero and 65 exits in the affirmative group remain feasible. An overall total alone resolves no direction.
3. Why do those extremes fit? Each of the four groups has at least as many known affirmative respondents as exits, and enough known negative respondents to cover all exits too. Assign any required mix of exits among those respondents. Distribute extra affirmative classifications among nonrespondents independently. This constructs every K and J pair without changing any source total. If a different table violates the condition, stop and derive its constraints from scratch.
4. Suppose only q exits have a known hypothetical classification, of which s are affirmative. The smallest possible J is s and the largest is s + 65 − q. Evaluate the smallest J at the greatest K for the lower limit and the largest J at the smallest K for the upper limit. Compare with [2,211 combinations](results/exits.csv). No probabilities attach to those combinations.
5. Rebuild from the four rows alone, with no generated files or key. Verify q = 0 against [the earlier pooled result](../results/bounds.csv). Test q = 65 with J equal to 17, 18, 32 and 33. Try 24 and find the two consecutive K values that reverse the sign.
6. Extend with a much smaller response margin in one unit. Explain why the proof in step 3 might fail. Keep a rejected input in your test record.
7. Defend an answer to the board. Would collecting one extra total establish cause? Which missing measurement matters? What privacy rights, permissions and scientific review would precede any use of staff information? Do not obtain or enter real records.

## Key and oral check

With all exit classifications hypothetically known, 0–17 affirmative exits force a negative difference and 33–65 force a positive one. Counts 18–32 leave the direction open. With partial information the earliest possible strict positive certificate needs 33 classified affirmative departures. The negative certificate needs 48 classified negative departures. Neither is a sampling target. No number of exit classifications guarantees resolution before observing the values.

For J = 24 the test is 24,000 − 65 K. At K = 369 the expression is +15. At 370 it is −50. [The two complete examples](results/witness.csv) match every original row while reversing the sign. The difference is very small. A direction alone has no operational or causal interpretation. Give one point each for reconstructing the cells, verifying the group constraints, producing both examples and declining a causal interpretation. A score is practice feedback only.

[Design](design.md) and [input fingerprints](inputs.sha256) precede the calculation. From this folder run `shasum -a 256 -c inputs.sha256`, `python3 -B linkage.py replay` with a fresh path, `diff -r results replay` and `python3 -B -m unittest -v`. Tests enumerate small populations, verify all 14,916 margin pairs, compare signs, reject invalid tables and reproduce outputs. No new human classification or individual linkage has occurred.
