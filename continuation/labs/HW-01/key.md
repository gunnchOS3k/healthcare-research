# HW-01 · Worked checks

Use after an attempt. Retain a failed first calculation in your private notes and explain what changed.

## Count and rate checks

North in the lower band has 10/100 exits, 75/100 respondents and 28/75 yes among respondents. The all-staff yes bounds are 28% and 53%, because 25 responses are missing. The pooled lower band has 500 staff, 26 exits, 425 replies and 110 yes. The pooled higher band has 500 staff, 39 exits, 350 replies and 161 yes.

Higher minus lower exits equal 7.8% − 5.2% = +2.6 points. Within North the comparison is 9% − 10% = −1 point. Within South it is 3% − 4% = −1 point. At 50% North the rates are 7% and 6%, and at 70% North they are 8.2% and 7.2%. Equal weighting answers a hypothetical comparison with the same mix, even though the original groups have different compositions.

## Stress test

With a and b the lower and higher North fractions and d the imposed shift in points, the gap is d + 6(b − a). At d = −1 a reversal needs a share difference greater than 1/6. With ten-point increments that requires at least two steps. For a = 0 there are nine possible b values. For a = 0.1 there are eight. The series ends at one, totaling 45. With d = +1 there are 45 reversals in the opposite direction. At zero shift 11 pairs tie and 110 differ, with no strict reversals.

## Survey

The difference among respondents is 46.00% − 25.88% = +20.12 points. Across all staff it spans 32.2% − 37% = −4.8 to 62.2% − 22% = +40.2 points. There are 76 × 151 = 11,476 pairs of missing yes totals. Of these, 300 yield a negative difference, 25 yield zero and 11,151 yield a positive difference. Equality requires the lower band to add 51 more yes answers than the higher band. Thus 51 versus zero is the first tie. A higher-band addition of 15 requires 66 additional lower-band yes answers. We have no evidence that the count pairs are equally likely.

## Extensions and debugging

Changing 36 to 44 exits gives +1 point within North and −1 within South. Both standardized rates equal 7% at 50% North. The separate independent exercise changes 16 to 12 in South, making South's contrast zero. The pooled gap then becomes 7.8% − 4.4% = +3.4 points. Equal weighting yields 6.0% − 6.5% = −0.5 point. Only a zero North weight removes the standardized difference.

If the pooled and equal-mix results match unexpectedly, check whether you averaged percentages instead of counts. If all survey bounds collapse, check missing staff against replies. If the sign table has too few pairs, include both zero and the maximum in each loop. If there are 11,476 ties, inspect absolute cell references and band labels.

[Reference code](../../../projects/HW-01/run.py) · [Automated checks](../../../projects/HW-01/test_workforce.py) · [Committee memo](../../../projects/HW-01/memo.md)

## Comparison check
1. Change high-overtime reporting adjustment from 0 percentage points to −5 percentage points. Keep nonresponse odds multipliers of 1 for both groups.
2. exhaustion_gap_pp on lines 2 and 3 — 7.297619 − (12.297619) = -5.000000. Interpret as percentage points, high minus low.
3. The board question needs a separate measurement. Give one affected group, identify the resource constraint in the question and specify a reversal threshold. If you lack a price or denominator, leave it unknown and say how you would measure it. Review the decision memo after writing your answer.

## Oral review
Score 0 for missing, 1 for explained with help or 2 for independently demonstrated on each of five tasks. Name the unit and denominator, reconstruct a reference case, change one assumption, detect a failure and defend a decision including who could be missed. Ask for the source row and a counterexample. Record help separately. No score or completion is assigned here.