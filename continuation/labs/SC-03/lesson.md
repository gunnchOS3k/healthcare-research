# When is a cart worth replacing?

1. Compare the zero and positive downtime valuations.
2. Cart A starts at age two. Retaining it for one year costs $195 in repairs and five hours out of service.
3. At $60 per hour, first-year operating cost is $495 before discounting. Check lifecycle.csv.
4. Discount immediate purchases by year minus one and later charges by year. Subtract salvage once. If replacement appears artificially cheap, check that eight carts incur both acquisition and retirement costs.
5. Reconstruct with the raw kit only.
6. Remove the final resale credit and retest the choice.
7. Defend when losing access to spare carts might affect departments differently.

Checks. What is immediate replacement spend? Is it authorized at $22,000? What age feeds salvage if replacing in year five?

## First practice session · read a comparison
Open Experiment. Select setting = 5-60-26000-0. Choose Keep for comparison. Find total usd. Write down the reading and what one row represents.
Select setting = 5-60-26000-1. Read the labels as printed, keeping any numeric codes as text. Both cases use 5% discount, $60 per lost hour and $26,000 cap. The reading represents discounted five-year cost in USD.

1. Identify the change in replacement date. Give both values and the units or categories. Which features stay fixed?
2. What happened to total_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the full maintenance period. Which smaller site cannot afford the purchase despite lower total cost?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect costs.csv, fleet.csv, terms.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
