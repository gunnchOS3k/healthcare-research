# Releasing expansion funds

1. Explore. Compare all three rules at annual funds 60 and dip 30.
2. Explain. A 50 capital payment plus a 20 reserve needs 70 available. The first year provides only 60.
3. Reproduce. From planning run `python3 -B run.py --output replay`. Filter annual.csv to the Run case.
4. Guided rebuild. Make five rows. Carry closing cash into next year's opening column. Add receipts, subtract prior annual commitments and compare to the gate. Pay only if the gate clears. A reserve stays in cash.
5. Independent. Rebuild without the schedule. Check that you retry the same pending phase.
6. Extend. Delay by one year after a failed gate and quantify the effect.
7. Defend. State which promise should wait when the evening site competes with reserve protection.

## Self-check
1. When does phase one clear the Legacy gate?
2. How much remains after five Run years?
3. How can Buffer change timing without changing the final phase count?

## First practice session · read a comparison
Open Experiment. Select setting = Free 60 dip 30 rule Legacy. Choose Keep for comparison. Find end kusd. Write down the reading and what one row represents.
Select setting = Free 60 dip 30 rule Run. Read the labels as printed, keeping any numeric codes as text. Both cases use $60,000 annually with $30,000 dips in years 2 and 3. The reading represents closing cash in thousands of USD.

1. Identify the change in phase funding rule. Give both values and the units or categories. Which features stay fixed?
2. What happened to end_kusd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price delayed opening alongside capital payments. Which community waits through an unfunded phase?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect phases.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
