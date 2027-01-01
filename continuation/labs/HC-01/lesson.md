# When do gaps matter?

1. Explore. Sort packet indices into report envelopes.
2. Explain. Losing positions 3 and 4 touches two different envelopes.
3. Reproduce. In transport run `python3 -B run.py --output replay`. Trace start 3.
4. Guided rebuild. Add the stride modulo twelve. Mark lost positions once. Tally retained positions by envelope. Keep all start labels even when their masks repeat.
5. Independent. Start from report.csv and the challenge alone.
6. Extend. Move one packet in each report into the next group and retest.
7. Defend. Explain how to choose a minimum before looking at outcomes.

## Self-check
1. How many complete reports after losing positions 3 and 4?
2. What fraction of three-loss subsets spare R1?
3. Does every-second loss help at minimum two with three losses?

## First practice session · read a comparison
Open Experiment. Select setting = Burst lost 0 start 0 need 4. Choose Keep for comparison. Find usable reports. Write down the reading and what one row represents.
Select setting = Burst lost 1 start 0 need 4. Read the labels as printed, keeping any numeric codes as text. Both cases use start index zero and four packets required. The reading represents usable reports.

1. Identify the change in burst size. Give both values and the units or categories. Which features stay fixed?
2. What happened to usable_reports? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price retransmission. Which short report becomes useless even though most packets arrived?

## If you get stuck
Use All settings to check lines 2 and 74, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect report.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
