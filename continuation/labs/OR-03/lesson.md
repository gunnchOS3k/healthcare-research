# How much notice is useful?

1. Set the absence threshold to 20 and standby notice to 48. Predict why reminders both too early and too late may fail.
2. Explain the two tests. For an absent booking with a reachable channel and a 72-hour response window, a 24-hour reminder may release the slot but misses the 48-hour standby threshold.
3. Reproduce day one in booking_days.csv for a 48-hour reminder. Count the seven qualifying absence draws. Five release. Limit the replacements before subtracting them.
4. Make one flag column per rule. Calculate absent first, then released, then eligible for standby. Group by day before capping at three. Compare against zero lead. If the no-reminder scenario releases any slot, check the requirement that lead exceed zero.
5. Use the independent kit without the formulas.
6. Extend by shrinking standby capacity on selected days. Report how the best lead changes.
7. Defend a policy that offers a non-digital route. Explain how to assess burden without messaging anyone.

Check yourself. How many day-one slots remain empty at 20/48/48? Can an unreachable absence release a slot? Which lead can satisfy 96 hours of notice?

## First practice session · read a comparison
Open Experiment. Select setting = 20-48-0. Choose Keep for comparison. Find empty. Write down the reading and what one row represents.
Select setting = 20-48-48. Read the labels as printed, keeping any numeric codes as text. Both cases use absence draw threshold 20 and 48 hours of standby notice. The reading represents mean empty slots per day.

1. Identify the change in reminder lead. Give both values and the units or categories. Which features stay fixed?
2. What happened to empty? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include staff effort for failed contacts. Does a release rule disadvantage people who cannot answer at work?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
