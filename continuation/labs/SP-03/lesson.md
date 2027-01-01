# Which tasks lack owners?
1. Explore. Compare primary alone to a 30-minute backup request.
2. Explain. J3 declines at minute 10. Immediate fallback with 45 minutes to respond finishes at 55. With 30 extra staffing minutes that becomes 85 against a 60-minute deadline.
3. Reproduce. Run `python3 -B run.py ownership-copy` from coordination. Find J3 and J5 in SP-03-trace.csv.
4. Guided rebuild. Mark each valid acceptance. Flag missing or ambiguous names. Calculate fallback start before adding delay. Check that cases with two unresolved tasks are counted once at case level.
5. Alone. Use only the challenge and tasks. Reconstruct the case map from unit to facility to home.
6. Extend. Prevent two concurrent Desk1 reservations. Measure which conclusions change.
7. Defend. Explain the distinction between accepting work and completing it.

Check yourself. Who wins the J5 tie? What if no backup replies for J8? Does a refused task always miss its deadline?

## First practice session · read a comparison
Open Experiment. Select setting = backup 30 extra 0. Choose Keep for comparison. Find deadline gaps. Write down the reading and what one row represents.
Select setting = backup 30 extra 30. Read the labels as printed, keeping any numeric codes as text. Both cases use backup requested by minute 30. The reading represents tasks lacking ownership at deadline.

1. Identify the change in extra response delay. Give both values and the units or categories. Which features stay fixed?
2. What happened to deadline_gaps? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Fund backup response time. Who closes an unresolved task when two teams answer?

## If you get stuck
Use All settings to check lines 3 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect tasks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
