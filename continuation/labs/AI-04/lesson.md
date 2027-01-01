# Is the brief fit to discuss?
1. Explore. Compare number checks with a complete comparison.
2. Explain. D01 reports 81 late bookings. The register says 18 of 120, or 15%. Its review recommendation also differs from the source rule.
3. Reproduce. Run `python3 -B run.py fact-copy` from oversight and filter AI-04-trace.csv to D01.
4. Guided rebuild. Join period and area. Add four binary difference columns. Compare five times registered late against registered scheduled to avoid rounding. Count the maximum flag per row separately from their sum.
5. Alone. Rebuild the audit from the kit and save a row-level correction log.
6. Extend. Raise the review threshold and identify cases where the conclusion changes.
7. Defend. Explain why missing pilot context matters even when the arithmetic is right.

Check yourself. How many numeric errors? Does D06 pass the rule? What remains after scope checks?

## First practice session · read a comparison
Open Experiment. Select setting = all numbers. Choose Keep for comparison. Find missed. Write down the reading and what one row represents.
Select setting = all plus scope. Read the labels as printed, keeping any numeric codes as text. Both cases use all 12 briefs including the same eight faulty ones. The reading represents faulty briefs missed.

1. Identify the change in review coverage. Give both values and the units or categories. Which features stay fixed?
2. What happened to missed? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the second reading of a brief. Which small-unit decision changes if a population qualifier is omitted?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect briefs.csv, register.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
