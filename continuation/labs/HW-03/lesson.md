# The cost of an overlapping vacancy

1. Explore a six-week vacancy with 40 relief hours, 40 paid training hours, voluntary eligibility and a $16,000 program. Compare a calendar year with following all hires through completion.
2. Explain week six. A, B and C are vacant. Relief covers A. The remaining 80 agency hours cost $2,400 above regular payroll. Treat recruitment, vacancy and training as distinct expenses.
3. Reproduce week eight. A reaches hire and requires training. B takes internal relief while C needs agency. Confirm that A appears only in the hire column.
4. Build one column per post. Mark weeks from exit inclusive to hire exclusive. Count active vacancies, multiply by 40 and subtract allocated relief for agency hours. Add one recruitment event and one training event per included opening within the horizon. Remove A and B together and recompute. If totals differ, avoid summing separate savings that compete for the same relief pool.
5. Start over with only challenge.md and openings.csv. Compare all subsets at every size.
6. Extend by changing the week of H’s departure. Track which expense crosses the year boundary.
7. Propose independent validation using payroll categories and authorized aggregate schedules. Defend a minimum coverage guarantee for staff remaining on shift.

Check yourself. How much training is paid for A? Why is H’s training missing in the year view? Do two averted voluntary exits always cover the program in the opening scenario?

## First practice session · read a comparison
Open Experiment. Select setting = 6-40-40-year-voluntary-16000. Choose Keep for comparison. Find total usd. Write down the reading and what one row represents.
Select setting = 6-40-40-full-voluntary-16000. Read the labels as printed, keeping any numeric codes as text. Both cases use six-week lag, 40 relief hours weekly, 40 training hours, voluntary exits and a $16,000 program. The reading represents replacement cost in USD.

1. Identify the change in accounting horizon. Give both values and the units or categories. Which features stay fixed?
2. What happened to total_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include training that falls into the next year. Which team keeps covering a vacancy after the accounting period ends?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect openings.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
