# Language continuity

1. Explore. Change the label list in practice.html.
2. Explain. A missing Spanish step 2 allows step 1 without help.
3. Reproduce. In navigation run `python3 -B run.py --output check`. Filter PE-03.csv by language.
4. Guided rebuild. Mark remaining gaps after repair. Spend one assistance token at the first gap. Stop at the next. Keep unaided progress separate.
5. Independent. Rebuild the paths from labels.csv.
6. Extend. Remove English fallback and supply two assistance sessions.
7. Defend. Propose how qualified reviewers could test comprehension.

## Self-check
1. Where does Spanish stop after scheduling repair alone?
2. Is one assist enough there?
3. Is it enough for Arabic with the same repair?

## First practice session · read a comparison
Open Experiment. Select setting = spanish Original Unaided. Choose Keep for comparison. Find assisted steps. Write down the reading and what one row represents.
Select setting = spanish Original One assist. Read the labels as printed, keeping any numeric codes as text. Both cases use the original Spanish script. The reading represents assisted steps.

1. Identify the change in available help. Give both values and the units or categories. Which features stay fixed?
2. What happened to assisted_steps? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Compare support minutes with independent completion. Who needs help after an appointment change?

## If you get stuck
Use All settings to check lines 14 and 15, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect labels.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
