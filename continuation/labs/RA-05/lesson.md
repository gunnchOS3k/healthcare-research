# When evidence expires
1. Explore. Compare days 25 and 55 with updates enabled and 30 days of validity.
2. Explain. A rights record dated 20 is five days old on day 25. On day 55 it is 35 days old.
3. Reproduce. Run `python3 -B run.py dossier-copy` from rollout and open RA-05-trace.csv.
4. Guided rebuild. Filter future records before sorting. Keep the latest eligible row per gate. Flag missing, stale or unverified evidence. Count distinct gates with any defect.
5. Alone. Recreate the review decision and the evidence list using only the independent kit.
6. Extend. Remove one steward and replay. Document which role would need appointment.
7. Defend. Name a reason to halt even after the mock screen passes.

Check yourself. What is open on day 15? Does day 25 clear? Which gate reopens at day 55?

## First practice session · read a comparison
Open Experiment. Select setting = updates 0 day 15 valid 30d. Choose Keep for comparison. Find open gates. Write down the reading and what one row represents.
Select setting = updates 0 day 45 valid 30d. Read the labels as printed, keeping any numeric codes as text. Both cases use no updates and 30 days of validity. The reading represents open gates.

1. Identify the change in review date. Give both values and the units or categories. Which features stay fixed?
2. What happened to open_gates? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price source verification before any reuse. Which decision lacks a current rights or access record?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect additions.csv, dossier.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
