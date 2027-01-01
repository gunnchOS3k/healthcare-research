# Launch and fallback

1. Explore. Choose support 2 and connectivity 95. Compare four remedies without loss.
2. Explain. A has three support people but 93 successes in 100 checks. One failure reason suffices to defer it.
3. Reproduce. From readiness run `python3 -B run.py --output check`. Inspect DH-04.csv.
4. Guided rebuild. Apply losses before restoration. Compare successes divided by attempts to the floor. Check support separately. Sum manual tasks once per held site.
5. Independent. Build all choices from network.csv and the exercise alone.
6. Extend. Add a second outage. List which records must remain usable offline.
7. Defend. Propose a follow-up measurement of actual channel access before using the result.

## Self-check
1. Which team passes at 2 and 95 with no losses or remedies?
2. How many tasks require fallback?
3. With both remedies and three lost checks, who remains held?

## First practice session · read a comparison
Open Experiment. Select setting = Support 2 link 95 loss 0 fix None. Choose Keep for comparison. Find support holds. Write down the reading and what one row represents.
Select setting = Support 2 link 95 loss 0 fix Support. Read the labels as printed, keeping any numeric codes as text. Both cases use two-person minimum, 95% connection floor and zero checks lost. The reading represents teams held for support.

1. Identify the change in support at B. Give both values and the units or categories. Which features stay fixed?
2. What happened to support_holds? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Budget onsite support separately from connectivity. Can a remote office continue if help is unavailable?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect network.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
