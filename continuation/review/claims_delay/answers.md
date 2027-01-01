# Worked reconstruction

**1. Define the claim.** Mark a shortage only when the smallest close across months 1–16 is strictly below zero. A group is unresolved when its smallest possible minimum is negative and its largest possible minimum reaches at least zero. Count schedules separately from the distinct reports they generate.

**2. Recover the fixed year.** Month 1 costs $6,000 + 90 × $75 = $12,750. Its ordinary earnings are 980 × $14 × 0.96 = $13,171.20. Across the service year the ordinary payments total $169,131.20. Costs total $162,000. The 12,000 member-months imply a $120,000 benchmark. Outside spending totals $114,000. Half the $6,000 difference adds $3,000, so annual margin equals $10,131.20.

**3. Check the endpoints.** Immediate collections give a first minimum of $30,421.20 in month 1 and $37,131.20 at year end. A three-month lag gives −$9,703.80 in month 4 and −$3,894.40 at year end. Both end at $40,131.20. Changing collection dates alone cannot alter the annual margin with these fixed terms and full collection.

**4. Recover the report.** Choose two of twelve positions for threes and one of the ten remaining for a one. Of the 660 possibilities only `003310000000` and `030310000000` match every disclosed field. Preserve the leading zeros. The two payments associated with service months 2 and 3 are each $14,414.40. Exchanging their lags preserves both dollar totals and the counts.

| Cash calculation | First schedule | Second schedule |
|---|---:|---:|
| End of month 3 | $17,910.60 | $17,910.60 |
| Month 4 cost with no receipts | $13,200.00 | $13,200.00 |
| End of month 4 | $4,710.60 | $4,710.60 |
| Month 5 receipts | $0.00 | $14,414.40 |
| Month 5 cost | $13,875.00 | $13,875.00 |
| End of month 5 | −$9,164.40 | $5,250.00 |
| End of month 6 | $19,571.20 | $19,571.20 |

The first minimum occurs in month 5, the second in month 4. Their **minima differ by $13,875**, even though their month-5 closes differ by $14,414.40. The two histories also differ at month 2. The extra opening cash needed for nonnegative monthly closes ranges from zero to $9,164.40 across this pair.

**5. Generalize.** Check 3¹² = 531,441 schedules. As fields accumulate the number of schedules inside mixed groups falls from 498,179 to 278,794, 175,141 and 23,268. The corresponding counts of mixed groups are 53, 30,024, 38,455 and 10,005. Splitting one large group can create many small mixed ones. No frequency model turns these counts into risks.

**6. Resolve the sign.** The complete list of date differences for opposing outcomes is {2, 5}, {2, 11}, {5, 11}. For example, schedules `000000003310` and `010000003300` differ at dates 2 and 11, so requesting month 5 alone fails. No single date belongs to all three sets. Any two dates among 2, 5 and 11 meet all three sets. With ordered payments a three forces all later lags to be three too, since dropping directly to one or zero allows a later batch to arrive first. The count already determines the sign in this narrower universe.

**7. Challenge the assumptions.** For $100 reporting, months 2, 5 and 8 form one of five shortest lists. For $1,000 reporting one shortest list is 1, 5, 7, 8 and 11. These choices assume the newly requested dates have exact values. With ordered payments and an additional two-month lag, exact reporting now requires months 4 and 5. Compare `002210000032` and `003210000022`. Exchanging equal payments in service months 3 and 11 preserves the lag totals and quarter closes. They differ in month 5 and again in runoff month 13. Both have nondecreasing receipt dates. The first minimum is +$4,710.60 and the second −$9,164.40.

A defensible interpretation names the exact disclosures and possible delays. A month-end reconstruction cannot separate the order of events on individual days. Real assessments would require permitted cash records, contract terms, billing and payment dates, reconciliation of open items and independent confirmation of any financing policy.
