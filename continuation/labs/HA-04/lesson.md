# Follow the last unfinished task

1. Explore results.csv by reducing transport only. Predict what happens in a room where forms take longer.
2. Explain why the later task controls departure. For I01, 455 + max(20,35) gives minute 490.
3. Reproduce I01 with transport halved. Round 17.5 to 18 before comparing with forms. Read the before and after times in timeline.csv.
4. Import discharges.csv. Give each task its own residual column. Multiply by one minus its reduction fraction. Round up and take the maximum. Sum original minus revised delays. Divide once by 60.
5. Rebuild all scenarios with challenge.md and raw data only.
6. Extend by imposing sequential tasks and assessing the direction of bias.
7. Design and defend an audit that distinguishes an early clearance from a late vehicle without collecting identities.

Checks. How many minutes does halving transport recover for I01? What does eliminating paperwork alone save on I04? Can the two separate full savings be added? If sums disagree inspect rounding and parallel clocks.

## First practice session · read a comparison
Open Experiment. Select forms cut pct = 0 · transport cut pct = 0. Choose Keep for comparison. Find saved min. Write down the reading and what one row represents.
Select forms cut pct = 0 · transport cut pct = 50. Read the labels as printed, keeping any numeric codes as text. Both cases use unchanged paperwork duration. The reading represents minutes saved after overlapping waits.

1. Identify the change in transport duration removed. Give both values and the units or categories. Which features stay fixed?
2. What happened to saved_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Count the dispatcher only during extra coverage. Which late departures still wait after paperwork improves?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect discharges.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
