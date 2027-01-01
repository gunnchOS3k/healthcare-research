# Which detail should intake confirm first?
1. Explore. Compare serial and parallel reviews every day. Predict which measure will stay unchanged.
2. Explain. A05 needs an owner and attachment. Start on day two. Daily serial checks close those fields on days four and eight. Parallel closes on four and six.
3. Reproduce. From contracts run `python3 -B run.py delay-copy`. Filter checks.csv in the copy to case A05. The individual rows show which attempts closed each field.
4. Guided rebuild. For each missing field divide duration by check interval and round up. Multiply back by interval for elapsed repair time. Add times in sequence or take the maximum for parallel. Add the two processing days once. If rounds seem inflated, deduplicate case and day within each setting.
5. Alone. Use only the independent kit. Save your original process map and marginal savings by field.
6. Extend. Charge a minute of screening to each case. Discuss which role supplies this effort.
7. Defend. Describe a way to prevent missing documentation while preserving access for paper submissions.

Check yourself. Which field saves most days under daily serial reviews? What changes at two days? Why do parallel field savings overlap?

## First practice session · read a comparison
Open Experiment. Select setting = serial every 1d prevent none. Choose Keep for comparison. Find elapsed case days. Write down the reading and what one row represents.
Select setting = serial every 1d prevent owner. Read the labels as printed, keeping any numeric codes as text. Both cases use serial repairs checked daily. The reading represents total elapsed case-days.

1. Identify the change in intake prevention. Give both values and the units or categories. Which features stay fixed?
2. What happened to elapsed_case_days? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge the second review round. Which office waits longer when intake improves but downstream staffing stays fixed?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect repairs.csv, requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
