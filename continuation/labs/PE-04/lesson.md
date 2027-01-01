# Which desk should respond?
1. **Explore.** Keep both agents available. Increase transfer work from 15 to 30 minutes and compare how many responses miss their deadline.
2. **Explain.** In central routing at 30 extra minutes, Q01 occupies A until 45. Q02 could finish locally at 90 or remotely at 75. Its deadline is 75, so reserve B until 75.
3. **Reproduce.** Run `python3 -B run.py complaint-copy` in escalation. Open PE-04-trace.csv in the new folder. Filter to Q02 and Q04, then compare with unit routing.
4. **Guided rebuild.** Draw both queues on one clock. For each desk take the later of opening and last finish, then add service and any transfer charge. Update the chosen desk only. Compare sets of late IDs to uncover displaced work. Check tied arrivals by case ID if queues disagree.
5. **Alone.** Use the independent kit and calculate the 21 distinct settings. The unit baseline ignores transfer charge.
6. **Extend.** Test a protected local slot. Record both the rescued cases and those that wait longer.
7. **Defend.** Argue for a stopping rule when total overdue minutes improve but more people wait past deadline. Show how the exception owner verifies follow-up.

Check yourself. Is Q02 late at 75? When does Q04 finish in this example? Does the rescue rule remove every miss?

## First practice session · read a comparison
Open Experiment. Select setting = unit A starts 0 transfer 0. Choose Keep for comparison. Find late cases. Write down the reading and what one row represents.
Select setting = central A starts 0 transfer 0. Read the labels as printed, keeping any numeric codes as text. Both cases use A starts at minute 0 and transfer takes zero minutes. The reading represents late cases.

1. Identify the change in complaint routing. Give both values and the units or categories. Which features stay fixed?
2. What happened to late_cases? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget the second reviewer. Which complaint becomes late when another is escalated early?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect complaints.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
