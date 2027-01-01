# What can stay local?
1. Explore. Compare summary and rounded summary for coverage. Predict which error each could conceal.
2. Explain. Minute one has 35 total across four readings. Its mean is 8.75. Minute two has four measured zeros. Minute four has no observations.
3. Reproduce. Run `python3 -B run.py motion-copy` in permissions. Compare HG-02.csv and HG-02-trace.csv.
4. Guided rebuild. Keep the minute key even when values are absent. Sum count times mean over nonempty minutes, then divide by the total count. If payload sizes differ check key names, spaces and decimal formatting.
5. Alone. Rebuild five representations at three levels of detail.
6. Extend. Test an additional sensor and ask whether a minute number alone still identifies a row.
7. Defend. Explain why a smaller record may still reveal patterns.

Check yourself. What is the overall mean? Does summary preserve peaks? Is the smallest payload sufficient for coverage?

## First practice session · read a comparison
Open Experiment. Select setting = raw for mean. Choose Keep for comparison. Find fields shared. Write down the reading and what one row represents.
Select setting = summary for mean. Read the labels as printed, keeping any numeric codes as text. Both cases use the same mean recovery task. The reading represents fields shared.

1. Identify the change in export. Give both values and the units or categories. Which features stay fixed?
2. What happened to fields_shared? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare bytes and correct answers. Whose question can no longer be answered from the smaller payload?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect motion.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
