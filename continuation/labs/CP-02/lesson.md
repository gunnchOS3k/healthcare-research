## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/people/README.md for assumptions and units. The original rebuild assignment below remains separate.

# CP-02 · Rebuild an outreach comparison in seven steps

The task is to count each newly covered household once. Begin with two partners by hand, build a small spreadsheet, then let Python compare every combination. Keep the [worked key](../../../projects/CP-02/answers.md) closed until you have recorded a result.

## 1. Name the unit and inspect the inputs

Make a practice folder containing [tracts.csv](../../../projects/CP-02/tracts.csv), [partners.csv](../../../projects/CP-02/partners.csv) and a copy of [starter.py](../../../projects/CP-02/starter.py) named practice.py. Import the two CSV files into a new spreadsheet on sheets called Tracts and Partners, headers in row 1. Choose comma separation. Keep column A as text. Do not sort either sheet. Work in a separate workbook so the source files remain unchanged.

On Tracts, C and D are degrees of latitude and longitude. E counts households and G counts those reporting no available vehicle. F and H measure survey uncertainty. They are not additional counts. Record the totals from the following formulas in an empty sheet.

```
=COUNTIF(Tracts!E2:E207,">0")
=SUM(Tracts!E2:E207)
=SUM(Tracts!G2:G207)
```

Expect 201 populated origins and 18,435 households without a vehicle. State aloud why this cannot tell you how many people missed an appointment.

## 2. Turn one pair of points into minutes

Partners columns C and D hold the destination coordinates. Columns E and F indicate opening in each window. G is the cost in dollars. First imagine 3 km east and 4 km north. The straight distance is 5 km. A 25% detour gives 6.25 km, travel at 24 km/hour takes 15.625 minutes and waiting brings the total to 25.625.

On Tracts, put H1, H2, H3, A, B, C, D and E as column headings in I through P. Type this formula into I2. In all examples, type only the part starting with the equals sign into a cell.

```
=10+60*1.25*SQRT((83*($D2-Partners!$D$2))^2+(111*($C2-Partners!$C$2))^2)/24
```

Copy into J2 and change both Partners references to row 3. Continue up to row 9 in P2. Fill I2 through P2 down to row 207. The dollar signs lock the site while the origin row changes. J2 should display about 59.06. Keep full precision for the next step.

## 3. Count B and C once

For daytime at 30 minutes all eight sites are open. On Tracts add columns Q through W. Put each formula below in the corresponding row-2 cell, then fill down. Double minus converts true or false to 1 or 0.

```
Q2  =--AND(E2>0,MIN(I2:K2)<=30)
R2  =--AND(E2>0,Q2=0,M2<=30)
S2  =--AND(E2>0,Q2=0,N2<=30)
T2  =G2*MAX(R2,S2)
U2  =G2*MIN(R2,S2)
V2  =MID(A2,10,5)
W2  =G2*MAX(Q2,R2,S2)
```

Q marks the baseline. R and S flag B-only and C-only decisions after removing the baseline. A row may qualify for both. T counts either once, U counts their overlap and W includes the baseline again. Sum T and U separately. They should be 4,664 and 98. Check that the sum of W minus the sum of T equals 3,283. Do not hide zero rows and then assume SUM skips them.

## 4. Price the package and inspect the counties

Use the following on Tracts away from your data columns. Format the second formula as a percentage. Repeat with 18127 for Porter and 18091 for LaPorte. The smallest of the three final percentages is the floor. Note which county sets it.

```
=10000*SUM(T2:T207)/(Partners!G6+Partners!G7)
=SUMIF(V2:V207,"18089",W2:W207)/SUMIF(V2:V207,"18089",G2:G207)
```

Duplicate the sheet to test A+C. Change M2 in R2 to L2 and fill down. Change the cost references to G5 and G7 on Partners. Which plan wins on reach per $10,000? Test how adding the repeated counts back into T's total changes the answer.

## 5. Build the first Python functions

Open practice.py in a text editor. Open Terminal, type `cd ` with the space, drag in your practice folder and press Return. Run the following after each edit. A next-step message tells you which unfinished function was reached.

```sh
python3 -B practice.py
```

Replace each unfinished function body in order. Indent each body by four spaces. For minutes, convert the two longitude strings to floats, subtract and multiply by 83. Do the same with latitudes and 111. Use math.hypot for the straight distance and apply the detour, speed and wait.

For available, return an empty set when site[window] equals the string "0". Otherwise loop over tracts. Add each GEO_ID to a set only when int(tract["B08201_E001"]) is positive and the calculated time is at most the cutoff. Sets automatically keep each ID once. Check that the three daytime baseline sets together contain 40 IDs at 30 minutes.

## 6. Search all plans

For added, build two empty sets with set(). Loop through sites and use update to add eligible IDs to the baseline for existing sites or to a second set for selected candidates. Subtract the baseline set from the second. Sum the integer B08201_E002 field for matching tracts. Test B+C before continuing.

Import combinations from itertools. Build an alphabetized list of open option IDs and a dictionary of their integer costs. Name these variables options and prices. Start with an empty list named rankings inside choose_by_reach. This pattern includes choosing no partner. Indent the whole block by four spaces inside the function.

```python
for size in range(len(options) + 1):
    for ids in combinations(options, size):
        cost = sum(prices[i] for i in ids)
        if cost <= budget:
            label = "+".join(ids) or "none"
            rankings.append((-added(ids, window, cutoff), cost, label))
return min(rankings)[2]
```

The smallest negative count gives the largest gain. Ties then use cost and label. Once the starter passes, store a full record per plan. Compute both sums over the additional IDs, overlap as separate gains minus unique gain, efficiency for positive cost and county shares over the final union. A county code is the string slice GEO_ID[9:14]. Use the full county subgroup denominator.

## 7. Verify, explain and start over

Loop over day and evening and cutoffs 20, 30 and 45. Save route times and plan rows with csv.DictWriter. For each budget of $60,000, $90,000 and $120,000 filter eligible plans, then rank on each of the four metrics. Use negative score, negative subgroup additions, cost and label as the sorting key. Keep efficiency blank for the empty plan and score it at zero. Save 72 decisions.

Return to the original CP-02 directory with the same cd and drag method. Run the reference independently.

```sh
python3 -B run.py --output check
python3 -B -m unittest discover -v
```

Compare the [plan rows](../../../projects/CP-02/results/plans.csv) and [decisions](../../../projects/CP-02/results/decisions.csv) using their labels and scenario fields. Explain how closing H2 changes the baseline even if A+C adds the same number. Write three sentences for a committee stating the objective, tradeoff and one field check. Next rebuild from the [independent brief](../../../projects/CP-02/challenge.md) without practice.py.

## First practice session · read a comparison
Open Experiment. Select setting = day 20 nominal A+C. Choose Keep for comparison. Find worst retained. Write down the reading and what one row represents.
Select setting = day 30 nominal A+C. Read the labels as printed, keeping any numeric codes as text. Both cases use daytime, nominal selection and partners A+C. The reading represents additional no-vehicle households retained under the worst outage.

1. Identify the change in travel limit. Give both values and the units or categories. Which features stay fixed?
2. What happened to worst_retained? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare each expansion with the cheapest overlapping route. Which county loses the most reachable households if the trip is slower?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect partners.csv, tracts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
