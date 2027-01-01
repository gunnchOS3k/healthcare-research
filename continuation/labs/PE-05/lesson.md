# Restore a selection

1. Explore. Open practice.html, tab to Change and press Enter.
2. Explain. The new time field has an explicit label. Select a time before review.
3. Reproduce. In navigation run `python3 -B run.py --output check`. Find the clear design in PE-05.csv.
4. Guided rebuild. Start with no defects. Interrupt after selection. Uncheck restore and simulate another interruption. Record steps before manual re-entry.
5. Independent. Rebuild all combinations from controls.csv.
6. Extend. Try back navigation and reset before confirmation.
7. Defend. Design a check for duplicate submissions.

## Self-check
1. What does a generic first control block?
2. Does removing static defects guarantee completion?
3. Why does the demo permit retry?

## First practice session · read a comparison
Open Experiment. Select setting = Generic Pointer Trap interrupt 0 restore 0. Choose Keep for comparison. Find static defects. Write down the reading and what one row represents.
Select setting = Generic Pointer Clear interrupt 0 restore 0. Read the labels as printed, keeping any numeric codes as text. Both cases use generic label, pointer control, no interruption or restoration. The reading represents static defects.

1. Identify the change in keyboard trap. Give both values and the units or categories. Which features stay fixed?
2. What happened to static_defects? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost a manual recheck after the page changes. Can a person keep the original selection after an error?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect controls.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
