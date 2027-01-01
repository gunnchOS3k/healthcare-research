## Interpretation alert
The frozen experiments show version 1. It can misread a qualified bound as an exact value. The v1.1 guard also disagrees with a second decoder on new edge cases. Review the separate receiver audit. Human validation remains open.

# HI-05 | A minute with no signal
1. **Explore.** Compare writer A with B, then contrast zero to absent with an edited speed.
2. **Explain.** Session start plus six minutes gives minute seven at 00:01 UTC. It spans seconds 00 through 59. Zero arrivals leave no average to report.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-motion`. Compare recovered-A.json and recovered-B.json, then read trials.csv. Use the lab README for the independent libraries.
4. **Guided rebuild.** Number rows from one. Calculate start plus 60 times (index minus one) seconds. Key by observation ID. Check the device and target list. Translate a blank speed to missing, then require the components to agree. If midnight breaks the ordering, normalize offsets before sorting.
5. **Independent.** Use the HI-05 challenge and only its inputs to construct another collection.
6. **Extend.** Shift every clock together. Test the value of an external reference time.
7. **Defend.** How many received packets distinguish minutes 1 and 7? Which field can be legitimately zero? Why can a plausible change evade a parser? Defend one additional control.

## First practice session · read a comparison
Open Experiment. Select stream = A · trial = clean. Choose Keep for comparison. Find outcome. Write down the reading and what one row represents.
Select stream = A · trial = drop missing minute. Read the labels as printed, keeping any numeric codes as text. Both cases use writer A and historical receiver. The reading represents exchange status.

1. Identify the change in record for an absent minute. Give both values and the units or categories. Which features stay fixed?
2. What happened to outcome? Read the exact second status and give a reason for the transition. A category has no arithmetic distance.
3. Price the human verification queue. Can the receiving team distinguish missing from measured zero after a value is edited?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect session.json, windows.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
