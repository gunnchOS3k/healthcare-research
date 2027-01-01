# Restoring the booking ledger

1. Explore. Compare slot and ticket identifiers.
2. Explain. B appears twice with identical intent.
3. Reproduce. In continuity run `python3 -B run.py --output replay`. Review ledger.csv.
4. Guided rebuild. Group unique requests by slot. Match restored values. Mark absent, conflicting and version exceptions before counting eligible rows.
5. Independent. Rebuild the ledger including every hold.
6. Extend. Add another distinct request for C. Reverse the paper stack.
7. Defend. Describe what would permit a reviewer to close an exception.

## Self-check
1. Which slots need review in full East with B present?
2. Which of these clear in West?
3. What changes if B is absent?

## First practice session · read a comparison
Open Experiment. Select setting = East tickets 4 reverse 0 missingB 0. Choose Keep for comparison. Find held. Write down the reading and what one row represents.
Select setting = East tickets 4 reverse 0 missingB 1. Read the labels as printed, keeping any numeric codes as text. Both cases use East, first four tickets in original order. The reading represents held slots.

1. Identify the change in slot B on restored list. Give both values and the units or categories. Which features stay fixed?
2. What happened to held? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include time for paper reconciliation. Who adjudicates a stale entry when its digital copy has changed?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect paper.csv, restored.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
