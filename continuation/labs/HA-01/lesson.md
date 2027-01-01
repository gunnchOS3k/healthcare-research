# Is the crossing meaningful?

1. Explore results.csv at rate 1. Change only uniform duration scale from 1 to 0.8. Predict which queue becomes costly.
2. Explain two clocks. An arrival at 20 with a free desk at 25 starts at 25. Ten minutes of work finishes at 35. If a bay opens at 42, total waiting equals 5 + 7.
3. Reproduce the first visit with visits.csv. Add arrival and service, then stay, then turnover. Confirm in day1.csv.
4. Build one column per desk with a next-free time initially zero. Replace the smallest with the finish time. Sort finishes. Repeat with bays and turnover. Subtract service and stay from exit minus arrival. Check against daily.csv.
5. Close the guide and attempt challenge.md from a blank sheet.
6. Extend by recomputing the paired difference for long waits from daily.csv. Subtract desk from bay within each day before estimating uncertainty.
7. Propose a spending limit and defend a different allocation for shorter stays. Identify an unexpected harm.

Check yourself. How many remain at minute 600 on day one with a desk? Does a 60-minute wait count as long? Does usual uniform 0.8 clear the decision threshold? If values differ, sort by intake completion and exclude turnover after departure from waiting.

## First practice session · read a comparison
Open Experiment. Select rate = 1 · shape = uniform · scale = 1. Choose Keep for comparison. Find diff min. Write down the reading and what one row represents.
Select rate = 1 · shape = uniform · scale = 0.800000. Read the labels as printed, keeping any numeric codes as text. Both cases use arrival rate 1× and uniform durations. The reading represents minutes of mean wait, bay minus desk.

1. Identify the change in observation duration multiplier. Give both values and the units or categories. Which features stay fixed?
2. What happened to diff_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price both shifts including relief. Which late arrivals still wait an hour under the option that saves the most minutes?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect visits.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
