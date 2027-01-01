# Do shared savings finance coordination?

1. Start with the first setting. Compare month 12 with month 15 in cash.csv.
2. January’s benchmark less service cost gives $5,000. This contributes to the annual total. No monthly sharing is due.
3. Sum the 12 rows and apply the annual gate once. Confirm the first result in VC-02.csv.
4. Subtract separate annual coordination fees from program expense. Divide uncovered expense by the share and apply the minimum gate. For cash, shift monthly receipts forward one month. Check for a second copy of fees if settled cash differs from opening cash plus net.
5. Rebuild from challenge.md and network.csv.
6. Stress service spending. Compare zero and 25% downside.
7. Defend why a positive annual result can accompany a funding gap. Identify potential incentives to restrict access.

Check yourself. Is exactly the gate eligible? What is the first contract’s required savings? Can delayed payment change accrued net?

## First practice session · read a comparison
Open Experiment. Select setting = 0-50000-0.5-0-0-40000-3. Choose Keep for comparison. Find net usd. Write down the reading and what one row represents.
Select setting = 0-50000-0.5-0-0-60000-3. Read the labels as printed, keeping any numeric codes as text. Both cases use $0 extra spend per member-month, $50,000 gate, 50% share, 0% downside, $0 monthly member fee and three-month settlement lag. The reading represents net annual USD.

1. Identify the change in annual program cost. Give both values and the units or categories. Which features stay fixed?
2. What happened to net_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Separate the administrator fee from shared savings. Would a low-volume partner still benefit under the cap?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect network.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
