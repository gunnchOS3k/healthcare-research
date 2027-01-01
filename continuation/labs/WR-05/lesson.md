# Can the counter reverse the order?

1. Compare fixed speed with a 20-second B pause.
2. At 20 Hz, 0.55 seconds means eleven sample intervals.
3. Follow the first accepted timestamps in peaks.csv.
4. Keep the last accepted timestamp fixed after rejecting a peak. Reset for each trace. Count errors separately before adding absolute values.
5. Rebuild from the raw kit.
6. Vary the minimum by one sample and inspect the effect.
7. Defend why the rank can change with measurement settings alone.

Checks. Does a rejected peak reset the timer? How many B events remain after a pause? Can a longer separation reverse the rank?

## First practice session · read a comparison
Open Experiment. Select setting = fixed-0-0.25. Choose Keep for comparison. Find abs error. Write down the reading and what one row represents.
Select setting = fixed-0-0.55. Read the labels as printed, keeping any numeric codes as text. Both cases use fixed speed, no B pause and 20 Hz sampling. The reading represents sum of absolute event-count errors.

1. Identify the change in minimum peak separation. Give both values and the units or categories. Which features stay fixed?
2. What happened to abs_error? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include manual observer time. Does the job with more pauses appear to have less exposure solely because of counting error?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect labels.csv, signals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
