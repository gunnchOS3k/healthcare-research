# What does a vendor file demonstrate?
1. Explore. Compare promise and documented status for the same window.
2. Explain. V1's drill is 45 days old. A 30-day limit excludes it while a 60-day limit accepts it.
3. Reproduce. Run `python3 -B run.py file-copy` in permissions. Review HG-04-trace.csv by vendor.
4. Guided rebuild. Match bid and topic. Check the promise separately from file presence. Then check kind, signoff and age. Count a vendor once per setting.
5. Alone. Rebuild all category views and the combined screen.
6. Extend. Introduce a duplicate evidence identifier. Specify who should investigate it.
7. Defend. Distinguish a missing promise from a stale review and a missing drill.

Check yourself. Can V3 pass access review? Which record is missing for V4? Who clears all topics at 60 days?

## First practice session · read a comparison
Open Experiment. Select setting = all 15d promise. Choose Keep for comparison. Find unsupported passes. Write down the reading and what one row represents.
Select setting = all 15d file. Read the labels as printed, keeping any numeric codes as text. Both cases use all topics and 15-day validity standard. The reading represents unsupported vendor passes.

1. Identify the change in review requirement. Give both values and the units or categories. Which features stay fixed?
2. What happened to unsupported_passes? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price the review of incomplete offers. Which smaller vendor lacks documentation despite a high score?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect commitments.csv, files.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
