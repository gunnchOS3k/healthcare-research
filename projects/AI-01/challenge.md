# AI-01 · Independent forecast audit

Work from a blank sheet or script with only demand.csv and this brief. These are fictional service counts. Keep a dated copy of the first attempt, decisions and outside assistance.

## Inputs and timing

The file has one row per calendar date from January 6 through June 29, 2025. Meadow and Harbor form the low-volume group, Central and Market the high-volume group. Verify 175 consecutive dates, unique rows and four nonnegative integer counts each day. Keep zeros. Reject gaps, duplicates or missing counts.

Reserve the first 63 days as history. For each target date from March 10 through June 29, forecast that day’s count separately for each service using the preceding 63 days. After scoring, the actual count becomes available to the next prediction. Divide the evaluation into four nonoverlapping 28-day periods from the first target. Do not randomize the order or round forecasts to integers.

## Deliverables

1. Build four methods. Use the count seven days ago, the mean of the preceding seven days, the mean of the four prior matching weekdays, and the three-match method below.
2. For the three-match method, consider each of the prior eight matching weekdays. Compare the total in the seven days immediately before each candidate with the total in the seven days immediately before the current target. Rank by the absolute difference, breaking ties with the most recent date. Average the observed counts on the three selected dates. Record the selected lags. Retest using one and five matches as sensitivity checks.
3. Save a forecast ledger with area, group, forecast origin date, target date, period, method, actual and forecast. Derive absolute error, positive shortfall and signed forecast minus actual. A shortfall is the amount by which the actual exceeds the forecast, zero otherwise.
4. Summarize each method over all area-days, each volume group and each area. Repeat by period. Report observation count, summed actual demand, mean absolute error, mean signed error, strict underforecast count and percentage, total shortfall, and both absolute error and shortfall totals as percentages of total actual arrivals. Leave the two volume ratios undefined when total actual demand is zero.
5. Draw a period-by-period chart. Test a constant series, a zero-demand period, a tie and a later count that must not affect earlier forecasts. Explain the data required to reproduce each forecast and count the additional operations needed for matching.
6. Write a one-page recommendation. Distinguish forecast performance by volume from individual fairness. Include one assumption that could invalidate your recommendation and one result that cuts against your preferred method.

## New decision problem

In the low-volume group only, charge two points per missing forecast unit and one per excess forecast unit. Rank the original four models by average points per area-day. At what relative cost of underprediction do the three-match method and the seven-day mean tie if the unit cost of overprediction stays at one? Show the calculation. Record whether the preferred model changes and which policy assumption caused it.

## Completion standard

Regenerate the ledger from the input with one command or documented workbook refresh. Reconcile row counts, all signs and scores within 0.001. Demonstrate one case without the program. An independent contribution should include a fresh question and your own reasoning beyond this reconstruction.
