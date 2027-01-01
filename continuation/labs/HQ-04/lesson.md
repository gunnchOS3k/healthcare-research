# HQ-04 | Who accepted responsibility?
1. **Explore.** Compare free, required and verified with time held constant. Predict whether filling every box resolves ambiguous ownership.
2. **Explain.** In T1 the first receiver acknowledges at minute 30. Unit C receives at 48. A 15-minute check finishes at 45, leaving three minutes. Always use the earlier applicable deadline.
3. **Reproduce.** From transfers run `python3 -B run.py first-copy`. Open first-copy/handoff-audit.csv. Filter to T4, then T7. Look at source_valid and policy_pass side by side.
4. **Guided rebuild.** Fill form.csv with one row per leg. Carry the B result forward into prior_leg_cleared for C. Look up task, language, due and the correct unit's owner. Check acknowledgments separately. Count each blank and each invalid leg once at its own level. If counts disagree, inspect T8 for multiple errors in one row.
5. **Alone.** Open just the independent kit. Rebuild the audit using the same cases. Save the first discrepancy before consulting the key.
6. **Extend.** Find the first extra integer delay that breaks T1. Test your boundary both ways.
7. **Defend.** Present a rule for routing a disputed transfer and a way to observe delays caused by review. Explain whose preferences are missed if language is omitted.

Check yourself. Which chain has two named owners? What is wrong with T7? Does a 15-minute review disqualify T1?

## First practice session · read a comparison
Open Experiment. Select setting = free +0 min. Choose Keep for comparison. Find false clears. Write down the reading and what one row represents.
Select setting = required +0 min. Read the labels as printed, keeping any numeric codes as text. Both cases use no added minutes. The reading represents invalid handoffs cleared.

1. Identify the change in handoff rule. Give both values and the units or categories. Which features stay fixed?
2. What happened to false_clears? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Count the reviewer time needed for held chains. Which sender is most exposed when identity evidence is incomplete?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect events.csv, form.csv, register.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
