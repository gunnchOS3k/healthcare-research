## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/people/README.md for assumptions and units. The original rebuild assignment below remains separate.

# PH-01 · From counts to a defensible access brief

**Goal.** Rebuild a regional analysis, explain what a survey margin means, and show how much a hypothetical service comparison depends on its assumptions. Work through three sessions of roughly 40–60 minutes, then take the independent assignment on a different day. A spreadsheet is enough. The Python path is optional.

## 1 · Predict before calculating

Read the decision at the top of the [case guide](../../../projects/PH-01/README.md). Write two sentences. Which county would you investigate if you cared about the largest number of households without vehicles? Which would you investigate if you cared about their share? Add one thing household vehicle availability cannot tell you.

Create a private working folder. Save [households.csv](../../../projects/PH-01/households.csv), [sizes.csv](../../../projects/PH-01/sizes.csv) and [tracts.csv](../../../projects/PH-01/tracts.csv). Make a workbook with sheets named Areas, Sizes and Tracts. Import each file, one per sheet, keeping the header in row 1, GEO_ID and size as text, and counts and coordinates as numbers. Keep the original row order during this exercise. Count 4, 16 and 206 data rows respectively. Work in the workbook so the CSVs remain unchanged.

## 2 · Read a denominator and its uncertainty

On Areas, columns C through F contain N (all households), MN (its margin), X (no vehicle) and MX (its margin). The first data row is Chicago. Rows 3 through 5 are the Indiana counties.

1. In G2 enter `=E2/C2`. Format this as a percentage with two decimals. Its stored value is a fraction.
2. In H2 enter the following calculation for the approximate 90% margin in percentage points. Keep this cell formatted as a number.

```text
=100*SQRT(IF(F2^2-(G2*D2)^2>=0,F2^2-(G2*D2)^2,F2^2+(G2*D2)^2))/C2
```

3. In I2 enter `=MAX(0,100*G2-H2)`. In J2 enter `=MIN(100,100*G2+H2)`. Both limits are numbers on a 0–100 scale. Fill G2:J2 through row 5.
4. Explain the subtraction. Households without a vehicle are included in all households. The [Census subset approximation](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2024_Instructions_for_Stat_Testing_ACS.pdf) uses that relationship. If the expression under the square root turns negative, switch to addition. Use this formula only for these positive denominators and shares under 100%.
5. In G6 calculate `=SUM(E3:E5)/SUM(C3:C5)` and in G7 calculate `=AVERAGE(G3:G5)`. Format both as percentages. Explain which gives equal weight to each household and which gives equal weight to each county. Check Lake against 7.19% before proceeding.

**Pause.** Compare Porter with LaPorte using X, then G. Why might a committee reach different decisions? Save a three-sentence interpretation before consulting the memo.

## 3 · Place areas on a common household-size distribution

On Sizes each block of four rows is a geography. Rows 2–5 are Chicago, rows 6–17 are the Indiana counties. Within each block, rows represent 1, 2, 3 or 4+ people. Check that each block's columns C and E sum to the corresponding totals on Areas. Stop and inspect the import if either fails.

1. Calculate each size-specific share with `=E2/C2` in G2 and fill through G17. Use the same margin formula from step 2 for each stratum in H.
2. In I2 calculate the fraction of the Indiana household pool in this size group. Lock the ranges so they stay fixed when copied.

```text
=SUMIF($B$6:$B$17,B2,$C$6:$C$17)/SUM($C$6:$C$17)
```

3. Fill I through row 17. Check that each four-row weight block sums to 1. In J2 use `=G2*I2` and fill down. Formatting G, I and J as percentages is helpful.
4. On Areas, in K2 use `=SUM(Sizes!J2:J5)`. Enter each subsequent four-row sum separately, starting at J6, J10 and J14. Format K as percentages. Compare K with G. The standardized percentage asks what the area's share would be with its own size-specific rates but the same household mix as the three counties combined. Do not attach the original margin to this new calculation.

## 4 · Build fictional destinations from real points

Keep Tracts in its imported order. Columns C and D contain latitude and longitude, E and G contain all households and no-vehicle households. Five rows have zero households. Retain them for auditing, giving them no influence on hub locations or eligible tract counts.

1. In I2 enter `=MID(A2,10,5)` to recover the five-character county code. In J2 enter `=C2*E2`, and in K2 enter `=D2*E2`. Copy I:K through row 207.
2. Farther right on Tracts, place 18089, 18127 and 18091 as text in U2:U4. In V2 calculate weighted latitude. For W2 change the first sum range from J to K for longitude. Copy V2:W2 down through row 4.

```text
=ROUND(SUMIF($I$2:$I$207,U2,$J$2:$J$207)/SUMIF($I$2:$I$207,U2,$E$2:$E$207),2)
```

3. Check the three county totals of E and G against Areas using SUMIF. The rounded coordinates describe invented hubs. Do not label them as clinics.
4. In L2 calculate grid distance to the first hub. Use the same formula in M2 and N2 with both hub row references changed to 3 and 4. Copy through row 207.

```text
=SQRT((83*(D2-$W$2))^2+(111*(C2-$V$2))^2)
```

5. Put the assumed detour multiplier 1.25 in U7. In O2 enter `=MIN(L2:N2)*$U$7` and fill down. The minimum allows travel to any of the three hubs. Distances are modeled kilometers. Keep full precision until display. Check the first route against 19.63 km.

## 5 · Calculate coverage and test sensitivity

1. Put speed 24 km/h, wait 10 minutes and cutoff 30 minutes in U8, U9 and U10. In P2 enter `=$U$9+60*O2/$U$8`. In Q2 enter `=IF(AND(E2>0,P2<=$U$10),1,0)`. Fill through row 207.
2. Sum Q2:Q207 to count qualifying tracts. In R2 and S2 multiply Q2 by E2 and G2 respectively. Fill down. Sum R for the number of households within reach, and sum S for the number without a vehicle within reach.
3. Divide the sum of R by all of E and the sum of S by all of G over rows 2–207. Never divide the sum of S by the sum of R for this outcome. That different calculation would describe the composition of the qualifying group.
4. On a new sheet record the input settings, qualifying tract count, two counts and two percentages as values. Repeat at 15, 30, 45 and 60 minutes for three speed/wait pairs (45, 0), (24, 10) and (24, 20). Keep 1.25 fixed. Confirm that widening the cutoff cannot remove a tract.
5. At 30 minutes repeat each mode with multipliers 1.00 and 1.50. Retain the three 1.25 comparisons. Make a chart with cutoff on the horizontal axis, percent of no-vehicle households within reach on the vertical axis and one line per mode/wait pair. Label it “Hypothetical coverage”. What changes when waiting alone increases?

## 6 · Translate the workbook into code and verify

Save [starter.py](../../../projects/PH-01/starter.py) beside the three input files. If Python is installed, open a terminal in that folder and run `python3 starter.py`. It checks the row inventory and prints the next unfinished task. Edit your copy with a text editor, completing one function and rerunning before the next.

- Use `int` on count strings and `float` on coordinates. Keep IDs unchanged. Implement the share and margin in `estimate`, returning both on a 0–100 scale.
- Group the size rows by size label to calculate four weights from county rows only. Multiply each rate by its weight and accumulate by GEO_ID. Confirm the weights sum to one.
- For each county sum coordinate times households, divide by total households, then round to two decimals. Take the minimum of three `math.hypot` distances for each populated origin.
- Compare unrounded travel time to the cutoff. Keep the two household numerators separate. Loop through the same 12 settings as in the workbook and export results with `csv.DictWriter`.
- Test an exact cutoff, a zero-household origin and a repeated identifier. Save input and output row counts and explain any discrepancies. Now compare your own result with the [worked key](../../../projects/PH-01/answers.md) and [reference tests](../../../projects/PH-01/test_access.py). Use the [case guide](../../../projects/PH-01/README.md) for the separate reference run.

## 7 · Start over and defend the work

Close the guide, workbook and reference materials. On another day take the [independent assignment](../../../projects/PH-01/challenge.md). After your first attempt, compare your reasoning with the [decision memo](../../../projects/PH-01/memo.md) and [D02 discussion](../../../projects/PH-01/D02.md). Distinguish a reproduced result from a question, design or analysis you developed yourself.

## First practice session · read a comparison
Open Experiment. Select setting = Tue walk 5 delay 0 visit 120. Choose Keep for comparison. Find compatible departures. Write down the reading and what one row represents.
Select setting = Wed walk 5 delay 0 visit 120. Read the labels as printed, keeping any numeric codes as text. Both cases use 5 minutes walking each way, no delay and a 120-minute visit. The reading represents compatible departures, route feasibility unverified.

1. Identify the change in listed closing time. Give both values and the units or categories. Which features stay fixed?
2. What happened to compatible_departures? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price a last-mile ride. Could someone unable to walk from the stop actually reach the desk and return the same day?

## If you get stuck
Use All settings to check lines 2 and 14, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect households.csv, sizes.csv, tracts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
