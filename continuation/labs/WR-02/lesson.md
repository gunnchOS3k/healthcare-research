# Which readings distinguish two rhythms?

1. Compare 8 and 40 Hz with all available readings.
2. A 3 Hz signal completes twelve cycles in four seconds. An 8 Hz stream contains just 32 samples.
3. In frequency.csv find the 5 Hz example at 8 Hz. Its apparent rhythm can also be produced at 3 Hz.
4. Build a time column from original sample index divided by 80. Remove gaps before centering. Score each candidate frequency and check results against the hidden labels. Never compress time after removing rows.
5. Attempt only the independent assignment and raw files.
6. Compare a continuous gap to losing alternating readings at the same retained count.
7. Defend a sampling decision under these artificial conditions and explain why no diagnosis follows.

Checks. How many readings survive at 40 Hz? What happens after alternating loss? Does every central gap cause an error?

## First practice session · read a comparison
Open Experiment. Select setting = 8-none. Choose Keep for comparison. Find alias count. Write down the reading and what one row represents.
Select setting = 8-alternate. Read the labels as printed, keeping any numeric codes as text. Both cases use nominal 8 Hz sampling and original timestamps. The reading represents traces above half the effective sampling rate.

1. Identify the change in sample removal. Give both values and the units or categories. Which features stay fixed?
2. What happened to alias_count? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the cost of a faster clock. Which motion becomes indistinguishable at the slower sampling rate?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect labels.csv, signals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
