# A short queue can conceal loss

1. Explore. Check availability and sizes.
2. Explain. At 120 bytes/s the first raw report takes five seconds to send.
3. Reproduce. In continuity run `python3 -B run.py --output replay`. Find drain.svg.
4. Guided rebuild. Track remaining space. For each survivor add offline wait to cumulative transmitted bytes divided by rate.
5. Independent. Recreate the tables using the challenge.
6. Extend. Keep the newest records first and check whose waiting times disappear.
7. Defend. Name a question a summary cannot answer.

## Self-check
1. Which raw items fit 1200 bytes?
2. How long does the first wait including transfer at 120 bytes/s?
3. How many summaries support raw inspection?

## First practice session · read a comparison
Open Experiment. Select setting = raw aggregate buffer 240 rate 60. Choose Keep for comparison. Find lost. Write down the reading and what one row represents.
Select setting = raw aggregate buffer 1200 rate 60. Read the labels as printed, keeping any numeric codes as text. Both cases use raw reports, aggregate use and 60 bytes per second. The reading represents lost reports.

1. Identify the change in buffer capacity. Give both values and the units or categories. Which features stay fixed?
2. What happened to lost? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price extra storage. Which report is discarded first and who must request a repeat?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect reports.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In mean_delay_seconds, the value −1 is a status code. No reports in mean. Leave it out of arithmetic and state how many cases you excluded.
