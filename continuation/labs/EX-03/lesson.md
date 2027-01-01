# Verify before counting time saved

1. Explore full intended uptake, 20-second repairs and a $300 license.
2. In January entry one takes 29 seconds of capture and 21 of verification. Its mismatch adds 20.
3. Check replay.csv. Manual time is 83 seconds, so this repaired entry saves 13.
4. Sum differences in seconds. Deduct training once. Divide the pre-repair time advantage by mismatch count to solve the time limit. If your result changes with license price, check which threshold you computed.
5. Start over with raw entries and challenge.md.
6. Increase correction burden without changing the encounter mix. Identify when time and money point in different directions.
7. Defend a manual fallback and a plan to measure interruption burden without recording personal content.

Checks. Are all attempted entries used? Does verification occur after fallback? What if no mismatch exists?

## First practice session · read a comparison
Open Experiment. Select setting = 100-20-0-0.5. Choose Keep for comparison. Find saved min. Write down the reading and what one row represents.
Select setting = 100-60-0-0.5. Read the labels as printed, keeping any numeric codes as text. Both cases use uptake threshold 100, no fee and 50% conversion. The reading represents annual minutes saved.

1. Identify the change in repair delay per mismatch. Give both values and the units or categories. Which features stay fixed?
2. What happened to saved_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price proofreading and fallback work. Who corrects the errors when automatic entry fails?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect entries.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In correction_limit_s, the value −1 is a status code. No errors to correct. Leave it out of arithmetic and state how many cases you excluded.
