# Can the decision be traced?
1. Explore. Compare all stages with source checks alone.
2. Explain. D05 records the right snapshot but V1 where M03 expects V2. Source alone cannot detect that version gap.
3. Reproduce. Run `python3 -B run.py history-copy` from oversight and inspect HG-05-trace.csv.
4. Guided rebuild. Join by period. Preserve blank fields. Check snapshot, then build, role and disposition. Require all checks up to the chosen stage. Test failures separately to avoid counting a single record twice.
5. Alone. Use the blank register to reconstruct both availability settings.
6. Extend. Separate the original reviewer from a second signoff. Mark absent assignments explicitly.
7. Defend. Show one complete trace whose decision content still needs review.

Check yourself. What is missing for D06? Is D07 resolved? Which fully traceable decision loses its status when M04 is offline?

## First practice session · read a comparison
Open Experiment. Select setting = complete stage 1. Choose Keep for comparison. Find passes with gap. Write down the reading and what one row represents.
Select setting = complete stage 2. Read the labels as printed, keeping any numeric codes as text. Both cases use complete history. The reading represents passes with unresolved gaps.

1. Identify the change in cumulative checks. Give both values and the units or categories. Which features stay fixed?
2. What happened to passes_with_gap? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate time to reproduce each release. Which downstream team inherits an undocumented dependency?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect decisions.csv, history.csv, record.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
