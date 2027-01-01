# Event completeness

1. Explore. Keep leading zeros in slot numbers.
2. Explain. Two sites can share slot and revision without describing one event.
3. Reproduce. In transport run `python3 -B run.py --output replay` and locate reverse-order rows.
4. Guided rebuild. Make a truth ledger of keys. Compare the projected keys and list all actions for each. Withhold credit if a field is absent.
5. Independent. Rebuild every combination.
6. Extend. Add two identical cancellations. Count payload and conflicts separately.
7. Defend. Distinguish an event decision from final slot status.

## Self-check
1. How many bytes in four complete rows?
2. How many projected keys if site disappears?
3. Does dropping action cause a key collision?

## First practice session · read a comparison
Open Experiment. Select setting = Omit none repeat 0 conflict 0 reverse 0. Choose Keep for comparison. Find reconciled. Write down the reading and what one row represents.
Select setting = Omit none repeat 0 conflict 1 reverse 0. Read the labels as printed, keeping any numeric codes as text. Both cases use no omission or repeat and original order. The reading represents reconciled events.

1. Identify the change in revision conflict. Give both values and the units or categories. Which features stay fixed?
2. What happened to reconciled? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget a reviewer for conflicting versions. Which update must stay unresolved after reconnection?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect changes.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
