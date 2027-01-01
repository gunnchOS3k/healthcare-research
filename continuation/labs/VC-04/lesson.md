# Who bears the next dollar?
1. Explore. Set lower to 90000, middle to 20% and tail to zero. Predict where provider exposure stops growing.
2. Explain. For 120000 the provider bears 90000 plus a fifth of 30000. The insurer receives the remaining 24000 of loss.
3. Reproduce. Run `python3 -B run.py loss-copy` from contracts. Inspect loss.svg alongside VC-04-trace.csv.
4. Guided rebuild. Make three columns for the lower band, middle width used and remaining tail. Multiply each by its own share. Subtract provider loss from total. Sort provider loss ascending and use rank 18. If both parties seem to benefit simultaneously, check loss conservation.
5. Alone. Use only terms and losses with the challenge. Chart each party and mark both breakpoints.
6. Extend. Add a hypothetical fixed charge for protection. Test which settings still reduce the provider's total burden.
7. Defend. Describe whose exposure increases when the provider is protected. What additional distribution data would change the comparison?

Check yourself. At 90000 who pays the next dollar? At 150000? What is the provider limit here?

## First practice session · read a comparison
Open Experiment. Select setting = lower 60000 middle 0% tail 0%. Choose Keep for comparison. Find provider p90 usd. Write down the reading and what one row represents.
Select setting = lower 60000 middle 0% tail 20%. Read the labels as printed, keeping any numeric codes as text. Both cases use $60,000 lower limit and 0% middle share. The reading represents 90th-percentile provider loss in USD.

1. Identify the change in provider share of tail. Give both values and the units or categories. Which features stay fixed?
2. What happened to provider_p90_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include reserve needs for a large loss. Which smaller contracting party bears the tail risk?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect losses.csv, terms.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
