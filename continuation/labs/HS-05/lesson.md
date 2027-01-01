# Which signals reach the board?
1. **Explore.** Compare count and rate spike rules before opening the context file.
2. **Explain.** S4 at week three has 22 outstanding against 200 requests. That is 11 per 100. The count exceeds 16, while its rate misses the spike threshold.
3. **Reproduce.** From escalation run `python3 -B run.py board-copy`. In board-copy/HS-05-trace.csv compare S4 and S7. Inspect S5 for a missing week.
4. **Guided rebuild.** Join by series and week. Count consecutive qualifying weeks, resetting on a gap or low value. Flag from the first qualifying endpoint onward. Use the maximum of binary flags for either. Compare the finished ledger with context only after the decisions are frozen.
5. **Alone.** Use the blank practice kit. Recreate all 14 settings. Verify that simultaneous triggers add one review.
6. **Extend.** Introduce a two-week pause after a review. Predict which board items disappear and recompute first-review delay.
7. **Defend.** Explain a control that would be falsely flagged under one workload definition. State what evidence would change its classification.

Check yourself. When does S5 first qualify with three consecutive weeks? Can S8 week three trigger? Does S4's high count prove worsening performance?

## First practice session · read a comparison
Open Experiment. Select setting = count persistent 3 weeks. Choose Keep for comparison. Find missed. Write down the reading and what one row represents.
Select setting = count persistent 4 weeks. Read the labels as printed, keeping any numeric codes as text. Both cases use count-based board signal. The reading represents missed event intervals.

1. Identify the change in persistence requirement. Give both values and the units or categories. Which features stay fixed?
2. What happened to missed? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price false alarms in minutes. Which low-volume unit is least likely to trigger the control?

## If you get stuck
Use All settings to check lines 3 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect backlogs.csv, context.csv, volumes.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
