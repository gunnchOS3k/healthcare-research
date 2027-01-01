# Who owns the check?
1. Explore. Compare the ownership batch alone with the verification batch alone.
2. Explain. P3 has a test but only seven of eight checks pass. The review at day 21 also misses a two-week cutoff.
3. Reproduce. Run `python3 -B run.py feature-copy` in rollout. Filter DH-05-trace.csv by P3.
4. Guided rebuild. Join on ID. Patch only populated columns. Separate missing design, failed checks, missing role and late or missing review. Do not subtract overlapping defects twice.
5. Alone. Use the independent kit and reconstruct every feature status.
6. Extend. Add a backup reviewer and a test for unavailable owners.
7. Defend. Identify the evidence needed to validate the scripted acceptance counts.

Check yourself. Which request lacks a criterion? How many qualify with both changes at day 30? Which miss day 14?

## First practice session · read a comparison
Open Experiment. Select setting = owners 0 verification 0 day 30. Choose Keep for comparison. Find traceable. Write down the reading and what one row represents.
Select setting = owners 0 verification 0 day 14. Read the labels as printed, keeping any numeric codes as text. Both cases use both ownership and verification updates off. The reading represents traceable features.

1. Identify the change in last allowed check. Give both values and the units or categories. Which features stay fixed?
2. What happened to traceable? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Time an independent check of each test. Who must review a change when the record has no responsible person?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect changes.csv, features.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
