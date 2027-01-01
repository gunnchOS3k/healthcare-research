# How much change would cover the initial cost?
1. Explore. Compare three active years at the start and end of the horizon. Keep discount at 5% and conversion at 100%.
2. Explain. At zero discount and full conversion, one avoided visit every year contributes USD 500 over five years. Divide 20000 by 500.
3. Reproduce. From contracts run `python3 -B run.py threshold-copy`. Compare threshold.svg with the adjacent visit counts in VC-05-trace.csv.
4. Guided rebuild. For each active year t discount the converted unit value by dividing by (1 + rate) raised to t. Sum, divide initial spending by that sum, then round up. Preserve inactive years in the calendar. Stop if the sum is zero.
5. Alone. Use only the independent kit. Rebuild all 36 combinations and classify thresholds beyond capacity separately from undefined values.
6. Extend. Include annual outreach costs in a separate version. Show what becomes infeasible.
7. Defend. Explain why a break-even condition cannot establish actual avoided visits or justify restricting access.

Check yourself. What happens at 46 full-profile annual visits and 5% discount with full conversion? Can 80 cover the delayed profile? What happens with zero conversion?

## First practice session · read a comparison
Open Experiment. Select setting = full rate 0% cash 100%. Choose Keep for comparison. Find net at cap usd. Write down the reading and what one row represents.
Select setting = full rate 0% cash 50%. Read the labels as printed, keeping any numeric codes as text. Both cases use full activity and 0% discount rate. The reading represents net USD at the visit limit.

1. Identify the change in cash conversion. Give both values and the units or categories. Which features stay fixed?
2. What happened to net_at_cap_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Check the annual staffing ceiling. Is the target achievable if one service cannot supply its share?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect assumptions.csv, profiles.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In annual_needed, total_needed, the value −1 is a status code. No positive cash value. Leave it out of arithmetic and state how many cases you excluded.
