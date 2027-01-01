# PH-02 · Should a small household estimate remove a tract?

[Open the atlas](results/index.html) in a local browser. Use a blank notebook. Keep the [instructor check](answers.md) closed until you have saved your own calculations. These are desk exercises on geographic estimates. No personal records or contact are involved.

1. **Predict.** Start at Reset comparison. The fixed list has ten places. Predict whether a minimum of 500 estimated households will exclude a larger share of the regional household total or a larger share of either gap. Record which comparison could challenge your prediction.
2. **Find the right denominator.** Open the denominator guide. Locate the same county and tract number in the [original data](../../../projects/PH-02/tracts.csv). Copy the full GEO_ID as text. Use B28001_E001 as N. Verify B28002_E001 agrees. Set D to B28001_E011 and B to N minus B28002_E004. Compute each share over N. Check that B equals the sum of B28002_E003, E012 and E013. Repeat for one zero denominator. Record why it has no rate.
3. **Work by hand.** Inspect LaPorte 426.02 and Lake 119. Calculate each relative gap using the full regional shares 29,304 / 307,402 and 16,438 / 307,402. Keep the smaller ratio as the score. Derive the possible count of households having both gaps from the two margins at fixed estimates. Use the map and then zoom. Explain which geographic features the display cannot show.
4. **Rebuild before comparing.** Start from the extract alone. Keep its 206 rows. Sort only positive denominators by decreasing score, breaking ties by ascending full ID. Retain ten and count counties. To reproduce the lower and higher views, calculate the two percentage margins using the method below. Clip each shifted share to 0–100%, divide by the unchanged regional share and rerank. Record the intersection with your first ten.
5. **Test the cutoff.** In a fresh sheet remove rows below a chosen whole threshold before selection. With no county minimum, find the first threshold that changes your list. Repeat with a requirement of one place in every county. Reserve each county's highest ranks first and use the remaining places for the best unselected scores. Repeat at 500. Sum N, B and D excluded from eligibility. Divide these three sums by their own original regional totals. Compare with your prediction and the atlas.
6. **Challenge the rule.** Test 2,217 and 2,218 with three places required in each county. Check how many eligible tracts remain in each county. Determine whether ten tracts could still be selected without the geographic rule. Try a blank value and then reset. For another independent check enumerate all nonnegative county splits totaling ten, place the best tracts in each county and compare feasible lists.
7. **Defend.** Present the original and one changed list in one minute. State which totals include all households, which describe the two gaps separately, and which geographic and survey assumptions remain unevaluated. Answer the questions below before consulting the key.

## Percentage margin recipe

Use numerator X with count margin MX and denominator N with count margin MN. For devices use no computer and its margin. For broadband use subscribers and their margin. A percentage complement retains the same absolute margin. Calculate 100 × √(MX² − (X / N × MN)²) / N. When the radicand is negative use addition in place of subtraction. For N = 0 leave the rate undefined. The special case X = N needs separate Census guidance and does not occur for either of these two numerators on the populated rows here. Shift only the rate, keeping the estimated counts unchanged. A rank change is a sensitivity result.

## Oral defense

- Why could a tract with the same two gap percentages as another tract produce a different lower-view score?
- Can the two gap counts be added to estimate households with either condition? What additional type of aggregate could help?
- Why can equal county minimums coexist with unequal coverage or an infeasible list?
- Which parts of this exercise would need a different data source to assess actual service quality or adoption?
