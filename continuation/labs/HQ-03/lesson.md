# HQ-03 • Compare incomplete follow-up

1. Explore. Set Initial Both with no assumed events in either unknown group. Change A alone to 50%. Predict whether the sign will change after reconciliation.
2. Explain. For A by phone, remove three repeats and two short windows from 65 screened to leave 60 eligible. Five events plus 47 clear statuses leave eight unresolved.
3. Reproduce. From outcomes run `python3 -B run.py --output check`. Find that row in check/attrition.csv. Verify the two recovered events and three recovered clear statuses leave three unresolved.
4. Guided rebuild. In a spreadsheet sum events and unknowns separately over channels for each program. Divide observed events by eligible minus unknown. For a scenario add the chosen share times unknown to events and divide by all eligible. Subtract B from A in points. Compare both extreme directions.
5. Independent. Use only the raw exercise. Save your result before opening the key. Keep the eligibility denominator fixed through reconciliation.
6. Extend. Test one additional verified record in each program. Describe whether resolving a single record could change the remaining tie.
7. Defend. Design a reconciliation audit for one channel. Explain how you would detect duplicates without using live records.

## Self-check
1. What is the initial observed A minus B gap?
2. What happens with 50% events among A unknowns and zero among B unknowns?
3. Can A still have a lower full-cohort rate after reconciliation?

## First practice session · read a comparison
Open Experiment. Select setting = Initial Both A 0% B 0%. Choose Keep for comparison. Find gap pp. Write down the reading and what one row represents.
Select setting = Initial Both A 0% B 25%. Read the labels as printed, keeping any numeric codes as text. Both cases use initial follow-up, both channels and A unknowns at 0%. The reading represents return gap in percentage points, A minus B.

1. Identify the change in assumed return rate for unknowns in B. Give both values and the units or categories. Which features stay fixed?
2. What happened to gap_pp? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare outreach costs with the width of the missing-outcome bounds. Which group could change the decision if contacted?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect cohort.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
