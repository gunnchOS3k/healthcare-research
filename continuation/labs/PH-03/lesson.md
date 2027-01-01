# PH-03 • Could someone understand the first step?

1. **Explore.** Compare strict and generous readings. Predict which omission will persist.
2. **Explain.** A page giving general opening hours earns a question mark for intake. Specific registration hours earn 1. No timing information earns 0. A general-hours-only page contributes one missing under strict scoring and none under generous scoring.
3. **Reproduce.** Run `python3 -B run.py --output check` from community and read check/PH-03.csv.
4. **Guided rebuild.** Start a table with one row per directory.csv page. Code intake, language or interpretation and service group. Use 1 for explicit text, ? for indirect hints, 0 if absent in the reviewed text. Count missing in each column. A complete row needs all three. Check the denominator after removing one page. A changed site warrants a dated new observation.
5. **Alone.** Recode the pages before consulting codes.csv. Document unavailable sites separately.
6. **Extend.** Separate service overviews from registration pages. Describe the tradeoff between comparability and sample size.
7. **Defend.** Explain why one page cannot establish service availability.

Check yourself. Is an office schedule an intake schedule? Is absence of a language statement proof of no support? Does omission change the denominator?

## First practice session · read a comparison
Open Experiment. Select setting = Strict all pages. Choose Keep for comparison. Find missing hours. Write down the reading and what one row represents.
Select setting = Generous all pages. Read the labels as printed, keeping any numeric codes as text. Both cases use all five dated pages. The reading represents pages missing hours.

1. Identify the change in unclear wording. Give both values and the units or categories. Which features stay fixed?
2. What happened to missing_hours? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Time a manual directory check. Which service can a reader with limited English verify without calling?

## If you get stuck
Use All settings to check lines 2 and 8, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect directory.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
