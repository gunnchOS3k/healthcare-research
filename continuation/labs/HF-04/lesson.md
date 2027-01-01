# What does the next kept appointment cost?

1. Explore single demand, high response and a $2,000 cap. Predict whether the higher-yield channel qualifies.
2. Distinguish attempts from gains. In January texting targets 105 appointments but can change only 11 misses. At 20% recovery the expected gain is 2.2.
3. Compute January spend of $120 plus 105 × $0.50. In outreach.csv divide the gain column by 100.
4. Sum annual dollars and gains before dividing. Next subtract text costs from call costs and divide by the extra yield only if positive. If your numerator doubles setup when volume doubles, separate setup from attempts.
5. Use challenge.md and bookings.csv alone to rebuild the grid.
6. Test an accessible alternate channel. Include a cost even when attendance does not change.
7. Defend an outreach plan against uneven access and an annual spending freeze. Identify the evidence needed to assess actual effects.

Check yourself. What is January text spending? Do the 53 unreachable misses convert? Can a negative difference in gains justify a favorable cost ratio?

## First practice session · read a comparison
Open Experiment. Select setting = 1-high-2000. Choose Keep for comparison. Find text gain. Write down the reading and what one row represents.
Select setting = 1-null-2000. Read the labels as printed, keeping any numeric codes as text. Both cases use baseline booking volume and $2,000 cap. The reading represents expected additional attendances from texting.

1. Identify the change in response scenario. Give both values and the units or categories. Which features stay fixed?
2. What happened to text_gain? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Count attempted calls and failed messages. Who is absent from both reminders when contact information is stale?

## If you get stuck
Use All settings to check lines 2 and 6, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect bookings.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In text_ratio, call_ratio, marginal_ratio, the value −1 is a status code. No positive gain. Leave it out of arithmetic and state how many cases you excluded.
