# PH-02 · Build a digital access atlas in seven steps

Imagine that you have ten opportunities to meet community partners. Predict whether a list based on broadband subscriptions alone will match a list considering devices as well. Write down why before you calculate anything. By the end you will be able to trace one tract from two Census estimates to its place on a map.

## 1. Set up a practice copy and choose the denominator

Create a folder called Atlas-practice. Copy [tracts.csv](tracts.csv) and [starter.py](starter.py) into it. Rename the copy of starter.py to practice.py. Save your spreadsheet separately so the CSV remains unchanged.

Import tracts.csv into a blank workbook as comma-separated data on a sheet called Raw. Preserve the header row and treat column A as text. A Census tract is a small statistical geography. Each row is one area. The two tables use the same household denominator. This is not a count of people, patients or subscriptions sold.

Open the [denominator guide](README.md) next to the sheet. In an empty column on Raw, compare the two household totals and their margins, then check the broadband categories. Type the following into T2 and fill through T207. Every cell should be TRUE. Dollar signs used later will lock reference ranges while you fill formulas down.

```
=AND(E2=I2,F2=J2,E2>=G2,I2>=K2,I2-K2=SUM(Q2:S2),COUNTIF($A$2:$A$207,A2)=1)
```

Duplicate Raw as a sheet named Work. On Work only, clear column T, sort columns A through S together by E descending and remove the five rows with zero in E. Verify that the last data row is now 202, then sort the entire data block by column A ascending. Leave that order intact. Use a separate copy for sorting rankings later.

## 2. Calculate both gaps for one tract

Work row 2 is Lake County tract 101. There are 1,813 households, 1,554 broadband subscriptions counted at the household level and 95 households reporting no computing device. Subtraction gives 259 households without a broadband subscription. Check the components in Q through S. The seven dial-up-only, 33 access-without-subscription and 219 no-access households sum to 259.

In Work, reserve T through W for the two gap counts and the two rates. Type the expression starting with the equals sign into the named cell, then fill through row 202.

```
T2  =I2-K2
U2  =G2
V2  =100*T2/E2
W2  =100*U2/E2
```

Use Number formatting with two displayed decimals. These formulas already multiply by 100. You should see 14.29 and 5.24. Keep the underlying values unrounded.

On a new sheet called Bench, use the following cells. B2 counts all regional households, B3 is the regional broadband gap percentage, and B4 is the regional device gap percentage.

```
B2  =SUM(Work!E2:E202)
B3  =100*SUM(Work!T2:T202)/B2
B4  =100*SUM(Work!U2:U202)/B2
```

Expect 307,402 households and percentages near 9.53 and 5.35. In B5 try `=AVERAGE(Work!V2:V202)`. A different answer is expected. That formula gives a tract containing 40 households the same weight as one containing 3,000.

## 3. Convert count margins to percentage points

The letter M in a source field indicates the survey margin of error. A count margin of 76 is measured in households. To describe uncertainty in a percentage, combine that margin with the denominator margin. We use the [Census subset approximation](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2024_Instructions_for_Stat_Testing_ACS.pdf).

First test an easy example. Take 50 of 100 households. Let the count margins be 5 for the subset and 6 for the total. Half of 6 is 3. The square root of 5 squared minus 3 squared is 4. Multiplying by 100 and dividing by 100 leaves 4 percentage points. If the subtraction inside the square root would give a negative value, the Census approximation switches to addition.

In Work use X for the broadband margin and Y for the device margin. L is the margin for subscribers, so use K divided by I for the subset proportion inside X. Subtracting the resulting subscriber percentage from 100 changes the rate but preserves its margin. H already refers to the direct no-device count.

```
X2  =100*SQRT(IF(L2^2<(K2/I2*J2)^2,L2^2+(K2/I2*J2)^2,L2^2-(K2/I2*J2)^2))/I2
Y2  =100*SQRT(IF(H2^2<(G2/E2*F2)^2,H2^2+(G2/E2*F2)^2,H2^2-(G2/E2*F2)^2))/E2
```

Fill down. Tract 101 gives 6.49 and 4.14 percentage points. Try Lake tract 102.07 as a fallback check. Its broadband margin is about 18.05 points. No published subset used here equals 100% of the denominator. Such a case needs the special Census rule before extending the study.

## 4. Combine rates without inventing household overlap

Comparing raw percentages could let the more common gap dominate. Divide each rate by its own regional benchmark, then take the smaller ratio. If the result exceeds one, both gaps exceed their benchmarks. A score of two means that both gaps are at least twice their respective references.

Use Z for the point score. In AA through AC move both rates down by their margins, stop at zero, then calculate the score again. In AD through AF repeat in the upper direction, stopping at 100. Fill through row 202. Keep the references on Bench fixed.

```
Z2   =MIN(V2/Bench!$B$3,W2/Bench!$B$4)
AA2  =MAX(0,V2-X2)
AB2  =MAX(0,W2-Y2)
AC2  =MIN(AA2/Bench!$B$3,AB2/Bench!$B$4)
AD2  =MIN(100,V2+X2)
AE2  =MIN(100,W2+Y2)
AF2  =MIN(AD2/Bench!$B$3,AE2/Bench!$B$4)
```

The point score for Lake 101 is about 0.98. Its broadband gap is above the regional share, while the device gap is just below. On Bench, try `=COUNTIF(Work!Z2:Z202,">1")` and repeat with AC and AF. The counts are areas, not affected households. The two endpoint views illustrate sensitivity. They are not formal significance tests.

Now consider what is possible inside tract 101. All 95 households without a device fit inside the 259 without a broadband subscription, or the two sets could be disjoint based on these counts alone. In Work the general formulas for minimum and maximum overlap are `=MAX(0,T2+U2-E2)` and `=MIN(T2,U2)`. Save these in AM and AN. Fill down.

## 5. Rank, compare and draw the atlas

For a rank, count how many rates are strictly larger, then add the number of exact ties from row 2 through the current row. The sheet is already sorted by GEO_ID, so ties have a deterministic order. Type the following in Work and fill down.

```
AG2  =SUMPRODUCT(--($V$2:$V$202>V2))+SUMPRODUCT(--($V$2:V2=V2))
AH2  =SUMPRODUCT(--($W$2:$W$202>W2))+SUMPRODUCT(--($W$2:W2=W2))
AI2  =SUMPRODUCT(--($Z$2:$Z$202>Z2))+SUMPRODUCT(--($Z$2:Z2=Z2))
AJ2  =SUMPRODUCT(--($AC$2:$AC$202>AC2))+SUMPRODUCT(--($AC$2:AC2=AC2))
AK2  =SUMPRODUCT(--($AF$2:$AF$202>AF2))+SUMPRODUCT(--($AF$2:AF2=AF2))
AL2  =MID(A2,10,5)
```

AG and AH rank the component gaps. AI, AJ and AK rank the joint point, lower and upper scores. The double minus converts a comparison into a one or zero. On Bench, count shared IDs in the joint point and lower top tens with the first formula. The second counts all households in tracts above both regional benchmarks.

```
=COUNTIFS(Work!AI2:AI202,"<=10",Work!AJ2:AJ202,"<=10")
=SUMIF(Work!Z2:Z202,">1",Work!E2:E202)
```

The first answer should be six. Repeat with AG and AH replacing AJ. Use AL to summarize counties. Codes 18089, 18127 and 18091 identify Lake, Porter and LaPorte respectively. For county counts use COUNTIF or COUNTIFS. For county rates divide the SUMIF of the gap count by the SUMIF of households and multiply by 100.

For a map add four plotting columns in Work. Subtract a common longitude and latitude origin and convert the local offsets to approximate kilometers. Choose an XY scatter chart with markers only. Add AO as x and AP as y for all points. Add AQ and AR as a second, darker series for the joint top ten. The formula NA() omits unselected points. It is intentional.

```
AO2  =83*(D2+87.54)
AP2  =111*(C2-41.24)
AQ2  =IF(AI2<=10,AO2,NA())
AR2  =IF(AI2<=10,AP2,NA())
```

Set axes to approximately 0–84 km horizontally and 0–60 km vertically with matching proportions. North should be up. Label the map as Census internal points. Compare the cluster near northern Lake County with the studio inset. The dots have no information about where a particular household lives.

## 6. Reconstruct the same calculations in Python

Open practice.py in a plain-text editor. In Terminal type `cd ` followed by a space, drag the Atlas-practice folder into the window and press Return. After each edit, save and run the command below. Replace one unfinished function body at a time. Keep four spaces before each line inside a function.

```sh
python3 -B practice.py
```

- In counts, use int on the CSV fields B28001_E001 and B28002_E001 and check they match. Return the total, total minus B28002_E004, and B28001_E011. Convert every count to an integer before subtracting.
- In benchmark, call counts for each row, sum the three columns separately and return the two percentages using the same total. Include no tract percentages in this step.
- In margin, set `term = (x / n * mn) ** 2`. Calculate `mx ** 2 - term`. If negative, replace it with `mx ** 2 + term`. Return 100 times sqrt of the result divided by n. Keep the special-case limits from step 3 in mind.
- In score, calculate both percentages and margins. Add shift times the relevant margin to each percentage. Use `min(100, max(0, value))` to keep each in range. Divide by reference[0] for broadband and reference[1] for devices. Return the smaller ratio.
- In shortlist, create one reference with benchmark(data). Keep only rows with positive household totals. Use the sorting pattern below, then return the GEO_ID values from the first k rows.

```python
ordered = sorted(valid, key=lambda r: (-score(r, reference, shift), r["GEO_ID"]))
```

Sorting the negative score puts the highest value first. A next-step message means the completed checks passed up to the next unfinished function. If an assertion fails, compare the row inputs and units first.

## 7. Finish the outputs and defend a decision

Once practice.py passes, extend a copy. Use csv.DictWriter with writeheader and writerows to save each list of records. Build a coverage row for each original tract and an atlas row for each populated one. For each of the three views, store the two percentages, their minimum normalized ratio and the three ranks. Use enumerate(ordered, 1) to assign ranks. Group by the county code slice `row["GEO_ID"][9:14]`. Repeat the same totals for the entire region. Count flags using a strict score greater than one.

For each view, rule and list size of 5, 10 and 20, collect a set of selected full IDs. Count shared IDs using `len(selected & reference_ids)`. Record overlaps with the same rule at point estimates, the joint rule at point estimates and the joint rule in that view. Save 27 comparison rows.

Return to the original PH-02 folder using the same cd method and run the reference separately.

```sh
python3 -B run.py --output check
python3 -B -m unittest discover -v
```

Compare your [coverage](results/coverage.csv), [atlas](results/atlas.csv), [regional summaries](results/regions.csv) and [list comparisons](results/sensitivity.csv) by geographic ID or scenario. Explain why Lake 304 and Lake 128 can change places depending on the objective. Propose one local check that goes beyond household technology. Then close this guide and rebuild with the [independent brief](challenge.md). Save your attempt before using the [worked key](answers.md).
