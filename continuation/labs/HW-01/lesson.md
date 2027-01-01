## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/people/README.md for assumptions and units. The original rebuild assignment below remains separate.

# HW-01 · From four rows to a defensible workforce brief

Allow three sessions of roughly 35 minutes, then a separate independent attempt. You need a calculator and a blank sheet. Python is optional for the first calculations. Create a personal folder, copy [cohorts.csv](../../../projects/HW-01/cohorts.csv), and record your prediction before opening any outputs.

## 1 · Experience the decision

A director asks whether the 5+ overtime group has higher turnover and whether exhaustion explains it. Split that into two questions. What is the outcome in each? Whose data are missing? Write a decision you would defer even if the arithmetic looked persuasive.

## 2 · Understand the denominators

1. In a spreadsheet import the CSV into a tab named Raw. Keep columns A and B as text, C through F as numbers. Check that the first record is North, 0–4, 100 staff. Preserve the supplied order for the cell addresses below.
2. Add headers in G through L for exit rate, participation, yes among respondents, missing, low bound and high bound.
3. Enter the expressions below in row 2 and fill down through row 5. Use percentage display except for J. Do not multiply by 100 again when formatting as percentages.

| Cell | Expression | Interpretation |
| --- | --- | --- |
| G2 | =D2/C2 | Share of staff leaving |
| H2 | =E2/C2 | Share answering |
| I2 | =F2/E2 | Yes among those answering |
| J2 | =C2-E2 | Number absent |
| K2 | =F2/C2 | Assume no additional yes answers |
| L2 | =(F2+J2)/C2 | Assume all missing say yes |

4. Check counts before analyzing. Each reply count must be positive and no larger than staff. Yes answers cannot exceed replies. Exits cannot be negative or exceed staff. Require one row per unit and band. Why would a zero reply count make I undefined?
5. Read the first row aloud. Ten people left among 100. The 75 people who answered are the denominator for a separate question.

## 3 · Reproduce the pooled finding

1. Put the exact texts 0-4 and 5+ in B8 and B9. In C8 enter `=SUMIF($B$2:$B$5,$B8,C$2:C$5)`. Fill across to F and down to row 9. Then copy G2 through L2 into G8 through L9 with relative row references.
2. Calculate the difference in points in a plain-number cell with `=100*(G9-G8)`. Compare with `=100*(G3-G2)` and `=100*(G5-G4)`. Pool counts before dividing. A simple average gives both units the same influence even if their sizes differ.
3. Write North's share of each band using C2/C8 and C3/C9. Now explain why the pooled contrast can point the other way. Check your denominators against [the summary](../../../projects/HW-01/results/cohorts_summary.csv).

## 4 · Reconstruct the unit scenarios

1. In N2:N12 enter 0%, 10%, through 100%. In O2 use `=N2*$G$2+(1-N2)*$G$4`. Use G3 and G5 instead in P2. Compute Q2 as `=100*(P2-O2)`. Fill down. This is direct standardization, calculating both bands as though they had the same mix. Graph O and P against N.
2. For a stronger test, create a second sheet named Mix. Use columns A to C for an imposed difference in points, the lower band's North fraction and the higher band's North fraction. For rows 2–364 use `=INT((ROW()-2)/121)-1`, `=MOD(INT((ROW()-2)/11),11)/10` and `=MOD(ROW()-2,11)/10`. Verify that the first block contains 11 × 11 pairs with a −1 shift.
3. Convert the lower band's unit rates to percentage numbers. For this file that gives North 10 and South 4. Enter D2 as `=4+6*B2`, E2 as `=4+6*C2+A2`, F2 as `=ROUND(E2-D2,8)`, G2 as `=F2*A2<0`. Fill down. Use cell references to Raw if you change the inputs. Count TRUE within each block. A null shift cannot reverse, though it can produce unequal pooled rates.
4. Pick one pair that reverses and one that does not. Which workforce composition would each imply? A count of grid cells is a description of your design, never an estimated probability.

## 5 · Independently reconstruct the survey comparison

In Raw, subtract the lower band's upper bound from the higher band's lower bound. Reverse the choice of endpoints for the maximum difference. Multiply differences by 100 to report points. Why does comparing respondents only answer a different question?

To recover every possible sign of the all-staff gap, open a new sheet. Place 0 through 75 down A2:A77 and 0 through 150 across B1:EV1. In B2 use `=(Raw!$F$9+B$1)*Raw!$C$8-(Raw!$F$8+$A2)*Raw!$C$9`. Fill across and down. Cross multiplication preserves the sign without rounding. Count negative, zero and positive cells in each row using COUNTIF. Which lower-band total gives the first zero in column B? Compare with [response_grid.csv](../../../projects/HW-01/results/response_grid.csv).

## 6 · Translate the work into Python

Save [starter.py](../../../projects/HW-01/starter.py) beside your input. From a terminal in that directory run `python3 starter.py`. Each unfinished function reports a checkpoint. Replace one placeholder at a time.

1. In pooled_exit_pct divide 100 times total exits by total staff for that band. The supplied total function converts CSV strings to integers.
2. In mix multiply each unit's rate by its fraction and sum. Use this function for both bands, first with one common weight and then with separate weights.
3. In survey_bounds find staff, respondents and yes counts by band. Return both percentages as a pair.
4. In scenarios nest three loops. Use the three imposed shifts, then two independent ranges from 0 to 100 inclusive in steps of 10. Convert percentages to fractions for mix. Append the shift, weights and higher-minus-lower result. Round only when comparing signs in floating arithmetic, or use exact fractions throughout.
5. In response_counts loop through both counts from zero to the number missing inclusive. Compare cross products, update one of three counters and return them as a tuple. Save one summary row per low-band count. Write each table with csv.DictWriter, a header and one row per scenario. Verify column names, ordering and row counts against [the file guide](../../../projects/HW-01/README.md).
6. Test a missing row and an unbalanced cohort. Compare your work to [the reference](../../../projects/HW-01/run.py) only after recording a discrepancy. For a separate check, run `python3 run.py --output scratch` beside the same input.

## 7 · Extend and defend

Change only North's higher-band exits from 36 to 44 in a copy. Predict whether a common mix will always give the same sign. Rebuild the comparison and document the point where the ranking changes. Now choose your own sensitivity question. Describe its limits, report one surprising result and defend a recommendation in two minutes.

Continue with the [independent challenge](../../../projects/HW-01/challenge.md). Use [worked checks](../../../projects/HW-01/answers.md) only after saving a dated attempt.

## First practice session · read a comparison
Open Experiment. Select setting = low odds x1 high x1 shift 0 pp. Choose Keep for comparison. Find exhaustion gap pp. Write down the reading and what one row represents.
Select setting = low odds x1 high x1 shift -5 pp. Read the labels as printed, keeping any numeric codes as text. Both cases use nonresponse odds multipliers of 1 for both groups. The reading represents percentage points, high minus low.

1. Identify the change in high-overtime reporting adjustment. Give both values and the units or categories. Which features stay fixed?
2. What happened to exhaustion_gap_pp? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Which unit loses coverage if a pooled difference drives overtime limits? Cost the relief shift and report survey nonresponse by unit.

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect cohorts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
