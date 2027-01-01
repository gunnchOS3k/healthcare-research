## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/ops/README.md for assumptions and units. The original rebuild assignment below remains separate.

# SC-01 · Rebuild a supply simulation in seven steps

A reorder point tells you when to buy. A lot tells you how many units arrive. A fill requirement tells you how much demand must be served. Your goal is to find the lowest holding cost that clears the requirement and explain what it gives up. The entire exercise uses invented inputs.

## 1. Price two orders

Copy [inputs.json](../../../projects/SC-01/inputs.json) and [starter.py](../../../projects/SC-01/starter.py) into a practice folder. Rename the copy of starter.py to practice.py. Open the JSON file in a text editor. Each name identifies an input. A list such as points means test each value separately.

Supplier A charges $10 per unit and B charges $11. A full order is 40 units. Price 40 from A, then 20 from each supplier. With a $12,000 cap, divide by each order price and round down. Record both whole-lot limits. Opening stock is already owned and holding charges sit outside the cap.

Replace the unfinished body of lot_cost in practice.py. Set the B quantity to half the lot using integer division for split and zero for single. Charge A for the remaining units. Return the total in dollars. Use four spaces for indentation. In Terminal, type `cd ` with a space, drag the practice folder in and press Return. After each edit run the following.

```sh
python3 -B practice.py
```

The first success message should say Prices match. The next-step message is expected while some functions are unfinished.

## 2. Create a calendar before ordering

A policy that orders less often should still face the same weather and requests. Generate every day's demand and late flags first. In draw, keep the supplied random generator. Create an empty list, then use this pattern inside a loop repeated for the number of days in the input.

```python
u, v, w = rng.random(), rng.random(), rng.random()
span = p["demand_high"] - p["demand_low"] + 1
need = p["demand_low"] + int(span * u)
rows.append((need, v < p["delay_probability"], w < p["delay_probability"]))
```

Initialize rows before the loop and return it after the loop. The plus one includes both demand endpoints. Each tuple holds demand, A's late flag and B's independent late flag. Even under shared delays you must consume all three draws. Later you will use A's flag for both suppliers in the shared scenario. Run the starter again.

## 3. Build the first ten days in a spreadsheet

Start a blank sheet. Put day, need, late A and late B in columns A through D, then type these first ten observations in rows 2 through 11. A one means late for orders placed that day. Use single sourcing at point 70 and $12,000.

| Day | Need | Late A | Late B |
| --- | --- | --- | --- |
| 1 | 19 | 0 | 0 |
| 2 | 22 | 0 | 0 |
| 3 | 20 | 0 | 0 |
| 4 | 14 | 1 | 1 |
| 5 | 22 | 0 | 0 |
| 6 | 26 | 0 | 0 |
| 7 | 12 | 1 | 0 |
| 8 | 25 | 0 | 0 |
| 9 | 15 | 0 | 0 |
| 10 | 27 | 0 | 1 |

Add headings E through Q in order. Use opening stock, receipts, served, lost, closing stock, position before ordering, units ordered, A due day, B due day, open units after ordering, cumulative dollars, holding dollars and shortage flag.

Type only the part starting with the equals sign into each indicated first-day cell. Initial open orders and prior spending are zero. K2 shows the first day's affordability check for a $400 lot. Day 58 is the last eligible review in a 60-day horizon.

```
E2  =100
F2  =0
G2  =MIN(E2+F2,B2)
H2  =B2-G2
I2  =E2+F2-G2
J2  =I2
K2  =IF(AND(J2<=70,A2<=58,400<=12000),40,0)
L2  =IF(K2>0,A2+2+4*C2,0)
M2  =IF(K2>0,A2+2+4*D2,0)
N2  =K2
O2  =400*K2/40
P2  =0.04*I2
Q2  =--(H2>0)
```

## 4. Carry the pipeline into tomorrow

Copy E2 through Q2 to row 3. Replace the following cells in row 3. The receipts formula looks only at earlier order rows and counts how many A lots fall due today. The position adds outstanding deliveries after removing today's receipts. Do not count a delivery in stock and in open orders.

```
E3  =I2
F3  =40*COUNTIF($L$2:L2,A3)
J3  =I3+N2-F3
K3  =IF(AND(J3<=70,A3<=58,O2+400<=12000),40,0)
N3  =N2-F3+K3
O3  =O2+400*K3/40
```

Fill E3 through Q3 down to row 11. Closing stocks for the first four days should read 81, 59, 39 and 65. Day 3's inventory position is 79 because a 40-unit delivery remains open. Day 4's new order is late, so it arrives on day 10. Keep the horizon at 60 even though the sheet shows a ten-day excerpt.

For an independent split scenario, duplicate the sheet. Replace F3 with the formula below, then fill down. Change 400 to 420 in the affordability and spending formulas in rows 2 and 3 and fill the second set down. Each half now uses its own due date. For a shared-delay copy use C instead of D in column M's due-date formula.

```
=20*COUNTIF($L$2:L2,A3)+20*COUNTIF($M$2:M2,A3)
```

To extend to 60 days, run the command below from your practice folder. Enter days 11 through 60 and continue the second-day formulas.

```sh
python3 -B -c "import practice; [print(i, d, int(a), int(b)) for i, (d, a, b) in enumerate(practice.draw(1), 1)]"
```

Sum Q for shortage days and P for holding cost. Compute fill as 100 times the sum of G divided by the sum of B. A day can lose many units but contributes at most one shortage flag.

## 5. Translate the sheet to Python

In one_run, start stock at the configured initial_units. Initialize total demand, lost units, shortage days and spend to zero. Create a dictionary named pipeline. Its keys are arrival days and its values are units due. Loop through the records using enumerate(path, 1). Unpack need and the two flags.

1. Receive shipments with `stock += pipeline.pop(day, 0)`. Taking the entry out prevents counting it again.
2. Compute served with min, subtract it from stock and update demand, unmet units and shortage-day totals. Keep holding in integer cents until the end.
3. Calculate `position = stock + sum(pipeline.values())`. If it is at most the point and normal delivery can occur by the last day, check the full lot price against remaining funds.
4. If affordable, add the full price to spend once. For each nonzero supplier quantity compute due day as day plus normal days plus extra days when late. Use A's delay for both halves under shared shocks. Accumulate deliveries with `pipeline[due] = pipeline.get(due, 0) + quantity`. If unaffordable record a blocked day.
5. Return total demand, lost units, shortage days and committed dollars in that order for the starter. In the full build also store holding, blocked days, ending stock and the sum of open quantities.

The starter switches to point 30 and $11,000 for its trajectory check. It should return 1,174 requested, 340 lost, 23 shortage days and $7,600 committed. Confirm that starting units plus ordered units equal served units plus remaining stock plus open orders.

## 6. Replay the grid and compare like with like

In summary, call one_run with draw(i) for i from 1 through 100. Sum the demand and lost columns. Return the pooled fill, calculated as `100 * (total_demand - total_lost) / total_demand`, together with the mean shortage days. Run practice.py again.

Extend a new copy to save the extra measures. Loop over three caps, two shock settings, five points and two sourcing modes. Save one row per run containing those keys, the run number and outcomes. Group runs by all four keys for the policy summaries. The 100 paths in each group request 120,549 units. Use the ratio of totals for fill and ordinary means for the other measures. Use csv.DictWriter to save results.

Match each split trial to a single trial with the same cap, shock, point and run. Subtract single shortage days from split shortage days. Use statistics.mean for the 100 differences, statistics.stdev divided by 10 for the standard error, and the mean plus or minus 1.96 standard errors as an approximate simulation interval. Count how many differences are negative, zero and positive. This interval describes repeat simulation noise under fixed assumptions.

## 7. Make and defend the decision

Filter each cap and shock group at 95%, 98% and 99% using unrounded fill. Sort eligible rows by mean holding cost, shortage days, committed dollars, point and source label. Repeat with the first two keys reversed. Record none when the eligible group is empty. Explain why lower stock might result from budget exhaustion. Write one sentence describing the risk that a pooled average hides.

Return to the original SC-01 folder and run the reference checks.

```sh
python3 -B run.py --output check
python3 -B -m unittest discover -v
```

Compare your daily trace with the [ledger](../../../projects/SC-01/results/ledger.csv), then the [policy grid](../../../projects/SC-01/results/policies.csv), [paired estimates](../../../projects/SC-01/results/paired.csv) and [choices](../../../projects/SC-01/results/decisions.csv). If a value differs, find the first day of divergence. Finish with the [independent brief](../../../projects/SC-01/challenge.md) and use the [worked key](../../../projects/SC-01/answers.md) only after a full attempt.

## First practice session · read a comparison
Open Experiment. Select setting = 20-10-0. Choose Keep for comparison. Find difference days. Write down the reading and what one row represents.
Select setting = 40-10-0. Read the labels as printed, keeping any numeric codes as text. Both cases use supplier B at $10 per unit and 0% sharing probability. The reading represents average shortage days, split minus single.

1. Identify the change in order lot size. Give both values and the units or categories. Which features stay fixed?
2. What happened to difference_days? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. How much backup stock fits under the cash ceiling? Check which unit loses supply if both vendors fail together.

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect inputs.json. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
