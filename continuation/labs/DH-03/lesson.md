# When is recovery complete?
1. Explore. Set two people, six minutes and a two-day outage. Predict how many reports wait when service resumes.
2. Explain. Two days generate 85 + 80. Day three adds 70. Each person has 180 free minutes for 30 reviews. The queue closes at 175.
3. Reproduce. Run `python3 -B run.py monitor-copy` from rollout. Compare queue.svg and DH-03-trace.csv in the new folder.
4. Guided rebuild. Carry the last closing queue forward. Add today's demand and subtract the smaller of available reports and staff capacity. Preserve arrival days to calculate waits. Check whether the first empty day stays empty.
5. Alone. Rebuild from week.csv and the challenge. Verify all arrivals against handled and pending.
6. Extend. Delay the first available shift by a day. Identify where capacity is most useful.
7. Defend. Explain why an average service rate cannot guarantee timeliness.

Check yourself. How many arrive over three weeks? What remains in the opening setting? What changes at five minutes?

## First practice session · read a comparison
Open Experiment. Select setting = 1 staff 5min 0d offline. Choose Keep for comparison. Find pending. Write down the reading and what one row represents.
Select setting = 1 staff 5min 2d offline. Read the labels as printed, keeping any numeric codes as text. Both cases use one staff member and five minutes per report. The reading represents reports pending at day 21.

1. Identify the change in initial outage. Give both values and the units or categories. Which features stay fixed?
2. What happened to pending? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Cost the recovery crew per day. Which old cases remain behind recently received work?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect week.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In recovery_days, subsequent_positive_days, the value −1 is a status code. No recovery in window. Leave it out of arithmetic and state how many cases you excluded.
