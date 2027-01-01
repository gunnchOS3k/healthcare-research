## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/tech/README.md for assumptions and units. The original rebuild assignment below remains separate.

# AI-01 · From an arrival calendar to an error audit

Plan three sessions of about 40 minutes before a separate blank rebuild. Use a fresh personal folder with [demand.csv](../../../projects/AI-01/demand.csv), a spreadsheet and, when ready, Python 3.9 or later. Date your prediction before opening any results.

## 1 · Experience the planning decision

Imagine tomorrow's count is four. Which miss matters more to a team, predicting two or predicting six? Both forecasts are two arrivals away. Only the first leaves two units above forecast. Choose one primary measure and one measure that could overturn your recommendation. Explain whose concerns each addresses.

## 2 · Get to know the calendar

1. Import the file into a sheet named Raw. Keep row 1 as the header. Columns A to E should contain date, Meadow, Harbor, Central and Market. Each subsequent row represents one day.
2. Confirm 175 dates and 175 numbers per service. Format column A as dates. From row 3 down, check that the current date minus the previous date equals one. A zero count is valid. An empty cell is a reason to stop.
3. Graph Meadow and Central separately against date. Mark March 10 as the first forecast target. Describe a difference in scale. The two low-volume streams are Meadow and Harbor. Those labels are given in advance, without using future counts.
4. Write down which row would be the latest known observation on March 9. Verify the answer is row 64. The first prediction belongs on row 65. Never include row 65 when constructing that prediction.

## 3 · Reproduce three transparent forecasts

In columns F through H on Raw, use the following expressions for Meadow at row 65. Copy down to row 176. Avoid rounding fractional estimates.

| Method | Cell | Formula |
| --- | --- | --- |
| Prior week | F65 | `=B58` |
| Previous seven days | G65 | `=AVERAGE(B58:B64)` |
| Four previous Mondays for a Monday target | H65 | `=AVERAGE(B58,B51,B44,B37)` |

For row 66 these references should each move one day forward. Check by hand. For a forecast in F65, use `=ABS(B65-F65)` for absolute error, `=IF(F65<B65,1,0)` for an underforecast flag and `=MAX(0,B65-F65)` for positive shortfall. If forecasting the exact count gives a flag of one, correct your inequality.

## 4 · Build the matching rule by hand

1. In a separate sheet called Match enter 7, 14, 21, 28, 35, 42, 49 and 56 down A2:A9. Each value steps backward from row 65 to a valid Monday.
2. Enter `=65-A2` in B2 for the candidate row number. In C2 retrieve that day's count with `=INDEX(Raw!B:B,B2)`. This is an earlier target whose outcome is now known.
3. In D2 enter `=SUM(INDEX(Raw!B:B,B2-7):INDEX(Raw!B:B,B2-1))`. This is the seven-day total immediately before the candidate date. Exclude the candidate itself.
4. In E2 compare that total to the latest known week using `=ABS(D2-SUM(Raw!B$58:B$64))`. Fill B through E down to row 9.
5. Rank by smallest distance first, breaking ties with the smaller lag. A convenient sort key in F2 is `=100*E2+A2` because all lags are below 100 and distances are whole numbers. Copy down. Average the C values of the three lowest keys. The first eight candidate totals should include 25 and 24. Check the winning dates before looking at the answers.
6. To repeat, use a target-row cell containing 65 and replace the constant 65 with that cell. Build both recent-week endpoints with INDEX using the target-row value minus 7 and minus 1. Advance to 66, then 67. The next step automates the full loop.

## 5 · Code the next-day loop

Copy [starter.py](../../../projects/AI-01/starter.py) beside the CSV. Open a terminal in the folder, run `python3 starter.py` and expect several unfinished checks. Implement a single function per pass.

1. In forecasts, the history list ends yesterday. Use `history[-7]` for the prior weekday, `sum(history[-7:])/7` for the recent mean and the four weekly lags for the third forecast.
2. In selected_lags, enumerate `range(7,57,7)`. For lag j, the earlier total comes from `sum(history[-j-7:-j])`. Sort the pairs of absolute distance and lag, take the first k pairs and return their lags. In forecasts average the corresponding values at negative indices. Log the lags so the choice can be audited.
3. In backtest loop through `range(63,len(series))`. At index t give forecasts only `series[t-63:t]`. Store the results before comparing with the count at t. Assign the period as `1+(t-63)//28`. Repeat independently for all four service columns.
4. Store one row per area, date and method in a list. Include the forecast, actual, positive shortfall, absolute error and the selected lags if applicable. Use csv.DictWriter to save a header and the rows. Your ledger should have 1,792 records.

## 6 · Compare methods without hiding smaller areas

1. In metrics, pair predictions with actual counts in the same order. Average the absolute differences, multiply the mean of the underforecast flags by 100, and sum positive shortfalls.
2. Group records by method and then by all services, high or low volume, or one area. Also group by each 28-day period. Divide total absolute error and total positive shortfall separately by total actual volume, reporting each as a percentage. Leave both blank for a group with zero total demand. Never divide by an individual day's zero.
3. Plot the four window MAEs for each model. Count how often the recent seven-day mean beats the prior weekday for all services and for the low-volume group alone. Repeat the neighbor calculation using one then five candidates. Treat this as a sensitivity exercise, without choosing a new model from the same scores.
4. Change a future Meadow count in a copy and check that forecasts through that date remain identical. Save the test before opening the [reference code](../../../projects/AI-01/run.py). The [output guide](../../../projects/AI-01/README.md) describes each table. Compare your estimates with [the ledger](../../../projects/AI-01/results/predictions.csv) to within 0.00001. Record discrepancies.

## 7 · Defend a choice

Brief a manager who cares about avoiding unexpected arrivals and another who wants to minimize overall error. Which two figures do they each need? Identify one reason low-volume comparisons may look worse even with smaller absolute misses. Explain why this analysis cannot assess individual fairness.

Close the reference and start the [independent challenge](../../../projects/AI-01/challenge.md). Open the [worked checks](../../../projects/AI-01/answers.md) only after saving your own result and a two-minute explanation.

## First practice session · read a comparison
Open Experiment. Select setting = original 1-112 all lag7. Choose Keep for comparison. Find shortfall pct. Write down the reading and what one row represents.
Select setting = original 1-112 all mean7. Read the labels as printed, keeping any numeric codes as text. Both cases use all areas and original evaluation days 1–112. The reading represents shortfall as percent of arrivals, change in percentage points.

1. Identify the change in forecast rule. Give both values and the units or categories. Which features stay fixed?
2. What happened to shortfall_pct? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Allocate the same float pool under each forecast. Which small service runs short even when overall error falls?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect demand.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
