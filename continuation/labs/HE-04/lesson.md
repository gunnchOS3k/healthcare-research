# Leadership simulation

1. Explore. Read case.md. Cover the second prompt and write your own decision.
2. Explain. Fourteen requests minus eight slots leaves six. A calculation alone says little about who bears the cost.
3. Reproduce. In training run `python3 -B run.py --output replay`. Read scores.csv beside each response.
4. Guided rebuild. Underline evidence and cost clauses. Reveal the second prompt and mark actions accounting for the funding limit. Add style points separately.
5. Independent. Recreate the scores from unmarked scripts.
6. Extend. Remove slogans and compare results at a fixed threshold.
7. Defend. Describe evidence needed to establish that two reviewers interpret the criteria similarly.

## Self-check
1. What does C earn without style?
2. At style four and threshold four can C pass ungated?
3. Does E address the budget cut?

## First practice session · read a comparison
Open Experiment. Select setting = linked 0 style 0 threshold 4 gate 0. Choose Keep for comparison. Find supported margin. Write down the reading and what one row represents.
Select setting = linked 0 style 2 threshold 4 gate 0. Read the labels as printed, keeping any numeric codes as text. Both cases use first prompt alone, four-point threshold and no mandatory gate. The reading represents score margin in points, A minus C.

1. Identify the change in slogan bonus. Give both values and the units or categories. Which features stay fixed?
2. What happened to supported_margin? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost a second scoring pass. Who benefits from style points despite an unsupported recommendation?

## If you get stuck
Use All settings to check lines 2 and 8, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect case.md, responses.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
