# Does confirmation prevent false actions?

1. Compare once, hold and twice on full range at 0.45.
2. Three consecutive highs at indices 5–7 trigger at 7, two intervals after onset.
3. Check triggers.csv and labels. A trigger without intent counts against the rule.
4. Track consecutive highs and lows, resetting the opposite counter at every transition. Preserve the first successful index. Exclude misses from average latency.
5. Rebuild with the independent exercise.
6. Compare smaller movement at both thresholds.
7. Defend a fallback mechanism for someone unable to repeat a gesture.

Checks. What is the example delay? Does one quiet sample suffice? Can undefined latency count as instant success?

## First practice session · read a comparison
Open Experiment. Select setting = full-0.45-once. Choose Keep for comparison. Find unintended. Write down the reading and what one row represents.
Select setting = full-0.45-hold. Read the labels as printed, keeping any numeric codes as text. Both cases use full range, threshold 0.45 and 50 ms between samples. The reading represents unintended triggers.

1. Identify the change in trigger rule. Give both values and the units or categories. Which features stay fixed?
2. What happened to unintended? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price confirmation time per command. Which unintended activations remain during idle periods?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect labels.csv, signals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In latency_ms, the value −1 is a status code. Latency undefined. Leave it out of arithmetic and state how many cases you excluded.
