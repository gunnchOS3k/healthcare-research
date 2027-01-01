## 1. Predict

State which rule you expect to minimize absolute error and which to distribute scarce tickets most effectively. Predict whether the same method protects both volume groups. Name your main contrast before calculating.

## 2. Check dates

Read design.md and inputs/demand.csv. Verify the calendar and the service order. Draw a timeline separating training, frozen levels, the seven provisional days and the next unknown demand. Mark what can be used at each forecast origin.

## 3. Calculate a forecast by hand

Take the first 63 historical rows. For Meadow compute the four rolling forecasts for the next date. Record how ties among candidate weeks are broken. Repeat once using provisional values in the final seven days. Explain the distinction between the weekly distance and the forecast.

## 4. Build a dated comparison

Generate the two histories for one seed. Compare their first and last shifted days. Allocate the first day at the middle budget. Show the quotas, remainders, tie order and final allocation. Then reveal final counts and score the placement. Test a separate example with equal remainder ties.

## 5. Reconstruct independently

Rebuild the entire historical and prospective grids from the raw file. Save one trace, one service-by-day ledger, paired seed summaries and the group totals. Keep the static forecast fixed and the versions of the rolling history separate. Compare predictions and placements on their own measures.

## 6. Challenge the comparison

Alter only future observations in a scratch copy. Check all earlier allocations. Test an all-zero forecast, an exactly exhausted budget, a revision just outside the seven-day window and a group with no arrivals. Enumerate all possible ticket splits for a small invented example and compare the least possible shortage. Explain why the day is a poor independent replication unit here.

## 7. Defend the decision

Give one overall comparison and one group comparison. Explain any disagreement between placement loss and prediction error. Identify the strongest assumptions about finalization, fungibility and synthetic path generation. Specify what a genuinely independent evaluation would require.
