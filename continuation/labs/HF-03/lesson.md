# Which unpaid bills still have a decision ahead?

1. Explore oldest first with three daily filings and a seven-day settlement. Compare age 60 to calendar day 90.
2. Explain C003. A day-one denial filed immediately receives a decision on day 57. Day 64 payment arrives at age 63.
3. Confirm its status in trace.csv. Add the five age buckets for eligibility in aging.csv and check against the initial face amount.
4. Create a queue of unfiled claims. Add each day's new records before sorting. Mark filing day once. Add decision and payment delays separately. Compare elapsed payment age against each cutoff, excluding zero payment-day markers.
5. Close the guide and reconstruct all eight settings using the independent kit.
6. Track which lower-value claims wait longer under value priority. If one category disappears, verify that pending decisions remain in the denominator.
7. Propose a time limit on low-value backlog. Defend whether the team should investigate denial origins before buying more capacity.

Check yourself. Is C003 unpaid at age 60? Does a final failure remain unpaid? Can the filing policy change final cash here?

## First practice session · read a comparison
Open Experiment. Select setting = 3-old-7. Choose Keep for comparison. Find paid age60. Write down the reading and what one row represents.
Select setting = 3-old-30. Read the labels as printed, keeping any numeric codes as text. Both cases use three daily filings and oldest denial first. The reading represents USD paid by claim age 60 days.

1. Identify the change in delay after successful decision. Give both values and the units or categories. Which features stay fixed?
2. What happened to paid_age60? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate working capital for appeals. Which unpaid claims will disappear from view if review stops on day 60?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect denied.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
