# Does the largest delay identify the best addition?

1. Compare batching with spacing before adding a server. Predict where arrivals accumulate.
2. Distinguish elapsed time from work. Day one ID 1 arrives at minute 1, reaches reception at 17 and finishes at 20. Its first wait is 16.
3. Follow that ID through lab_log.csv. Processing begins at 25 and finishes at 38. Final review ends at 44. The three service durations sum to 22.
4. Add a next-free column for each server. Start every clock at zero. Assign the earliest free server after sorting by readiness, update its clock and sort again for the next stage. Compute end minus arrival. For the percentile sort ascending. For the component analysis select four rows by elapsed descending and ID ascending. If components do not add to elapsed, check that each stage uses the same jobs.
5. Rebuild with only challenge.md and requests.csv.
6. Extend by tracking the original slowest jobs after a staffing change. Explain why some escape the tail.
7. Defend whether spacing merely shifts time before arrival. Propose a measure of upstream delay.

Check yourself. What is ID 1’s total wait? Which ascending position defines P95? Does doubling reception eliminate processing queues?

## First practice session · read a comparison
Open Experiment. Select setting = batch-none. Choose Keep for comparison. Find p95 min. Write down the reading and what one row represents.
Select setting = batch-reception. Read the labels as printed, keeping any numeric codes as text. Both cases use batched arrivals. The reading represents 95th-percentile duration in minutes.

1. Identify the change in extra staffing. Give both values and the units or categories. Which features stay fixed?
2. What happened to p95_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget staff at receiving and processing separately. Who waits longest after work moves to the next queue?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
