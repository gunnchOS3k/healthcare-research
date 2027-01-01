## Interpretation alert
The frozen experiments show version 1. It can misread a qualified bound as an exact value. The v1.1 guard also disagrees with a second decoder on new edge cases. Review the separate receiver audit. Human validation remains open.

# HI-02 | Can a valid link identify the wrong person?
1. **Explore.** Select clean, broken subject and reassigned patient. Predict which an index of known URLs could catch.
2. **Explain.** Each visit points to a person. A false active flag is information. For v1, 10 minutes to midnight plus 10 after gives 20 uninterrupted minutes.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-exchange`. Open visits.json and recovered-visits.json in that folder. The external columns remain unrun in this mode. Follow the lab README for the full check.
4. **Guided rebuild.** Read people.csv as text. Convert true and false to Boolean values. Build an ID dictionary. For each visit, expand its subject URL, parse timestamps with offsets, subtract instants in seconds and divide by 60. Map back and compare each retained value. If false becomes true, inspect whether you treated a nonempty string as truth.
5. **Independent.** Close the output files and start the HI-02 challenge with a new directory.
6. **Extend.** Try switching both the period and duration coherently. Predict which check can notice.
7. **Defend.** Does reversed order matter? Why preserve false? Can a correct duration and valid subject still give the wrong assignment? Present one negative control to the board.

## First practice session · read a comparison
Open Experiment. Select stream = visits · trial = clean. Choose Keep for comparison. Find outcome. Write down the reading and what one row represents.
Select stream = visits · trial = drop active. Read the labels as printed, keeping any numeric codes as text. Both cases use fictional visit exchange. The reading represents exchange status.

1. Identify the change in active field. Give both values and the units or categories. Which features stay fixed?
2. What happened to outcome? Read the exact second status and give a reason for the transition. A category has no arithmetic distance.
3. Budget one manual correction per exception. Can a record without a stable reference reach the wrong destination?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect people.csv, visits.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
