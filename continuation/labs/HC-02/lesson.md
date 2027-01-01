# Booking recovery

1. Explore. Separate per-minute rates from block counts.
2. Explain. Thirty minutes at midday creates 30 pending corrections.
3. Reproduce. In transport run `python3 -B run.py --output replay`. Check timeline.csv.
4. Guided rebuild. Start a balance at restart. Subtract capacity after adding arrivals and stop the balance at zero. For remaining work divide by sustained spare capacity and round up.
5. Independent. Build a shift comparison using the challenge.
6. Extend. Repeat with reduced incoming requests for the second half hour.
7. Defend. Describe a fair way to prioritize older corrections.

## Self-check
1. What is pending at shift change after 30 minutes offline?
2. At rate 15 and full penalty, how many remain after six blocks?
3. What happens with rate ten?

## First practice session · read a comparison
Open Experiment. Select setting = midday outage 10 rate 15 penalty 0. Choose Keep for comparison. Find blocks to zero. Write down the reading and what one row represents.
Select setting = midday outage 10 rate 20 penalty 0. Read the labels as printed, keeping any numeric codes as text. Both cases use midday, ten-minute outage, ten-minute blocks and no first-block penalty. The reading represents blocks until the queue clears.

1. Identify the change in recovery capacity. Give both values and the units or categories. Which features stay fixed?
2. What happened to blocks_to_zero? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include recovery staffing per block. Which office is still behind an hour after service resumes?

## If you get stuck
Use All settings to check lines 4 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect shifts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In blocks_to_zero, the value −1 is a status code. Queue does not clear. Leave it out of arithmetic and state how many cases you excluded.
