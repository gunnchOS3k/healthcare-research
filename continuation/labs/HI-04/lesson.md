# HI-04 | The cost of a safer prompt
1. **Explore.** Compare dual, prefill and confirm for visits v2 and v4. Write the error that each route could make.
2. **Explain.** In v1 the person ID, language and route are entered twice. Three plus three gives six fields. One verbal check consumes effort separately.
3. **Reproduce.** From informatics run `python3 -B run.py --out my-forms`. Open audit.csv and filter HI-04.
4. **Guided rebuild.** Draw intake → desk transcription → final language. Then draw intake → copied fields → language confirmation → correction if needed. For each visit count nonempty typed cells, checks and mismatches in separate columns. A missing language needs a correction. A missing ID stops the record. If totals disagree, check whether you counted a check as typing.
5. **Independent.** Start from a blank worksheet and the forms challenge.
6. **Extend.** Set confirmation time to three times entry time and test whether the work ranking changes.
7. **Defend.** Where does transcription introduce error? Which prefill misses a value? What additional time would erase the savings? Explain how to test this with consenting users.

## First practice session · read a comparison
Open Experiment. Select stream = v2 · trial = dual. Choose Keep for comparison. Find outcome. Write down the reading and what one row represents.
Select stream = v2 · trial = prefill. Read the labels as printed, keeping any numeric codes as text. Both cases use the same form v2. The reading represents form status.

1. Identify the change in entry method. Give both values and the units or categories. Which features stay fixed?
2. What happened to outcome? Read the exact second status and give a reason for the transition. A category has no arithmetic distance.
3. Compare the work of a correction with the cost of repeat contact. Can a person unable to verify verbally still complete the task?

## If you get stuck
Use All settings to check lines 6 and 7, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect forms.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
