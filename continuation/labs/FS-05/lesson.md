# Service intervals and downtime

1. Inspect one calendar. Predict how increasing inspection frequency changes direct and lost-hour costs.
2. Week one opens with an inspection. At $75 per hour its two hours add $150 to the inspection bill.
3. Match draw 1 against the first weekly ledger. At interval four, week five restarts the age clock.
4. Use week minus one modulo interval for age. Test the draw at that age. Sum each calendar independently and subtract the matched four-week annual total. If results drift, check whether repair incorrectly resets age.
5. Recreate the table from challenge.md and weeks.csv alone.
6. Estimate the lost-hour price where average costs of four and eight weeks tie at slope two.
7. Explain aloud why a small mean difference offers weak evidence for a change in practice.

Checks. What is draw one’s week-one total at $75? How many eight-week inspections occur? Does a repair reset age?

## First practice session · read a comparison
Open Experiment. Select setting = 4-2-75. Choose Keep for comparison. Find mean cost usd. Write down the reading and what one row represents.
Select setting = 1-2-75. Read the labels as printed, keeping any numeric codes as text. Both cases use failure threshold slope 2 per week and $75 per lost hour. The reading represents mean annual cost in USD.

1. Identify the change in inspection interval. Give both values and the units or categories. Which features stay fixed?
2. What happened to mean_cost_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include lost operating hours. Which unit bears repeated inspections without reducing failures?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect weeks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
