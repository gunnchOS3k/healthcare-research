# Which fields make a job possible?
1. Explore. Compare the reduced matrix with the union of assigned duties.
2. Explain. Booking a slot needs slot and type. Rescheduling adds a token. The role union displays one extra field on the first job.
3. Reproduce. Run `python3 -B run.py role-copy` in permissions. Inspect HG-01-trace.csv by task.
4. Guided rebuild. Split each space-delimited list into a set. Missing is required minus visible. Extra is visible minus required. Count a blocked role once even if both its tasks fail.
5. Alone. Rebuild the 24 settings from the independent tables.
6. Extend. Add an accommodation request and specify how the required set changes.
7. Defend. Explain who should resolve an interrupted scheduling task and how an exception would be reviewed.

Check yourself. How many reduced tasks succeed? Does the role union restore all tasks? Which tasks lose function when token disappears?

## First practice session · read a comparison
Open Experiment. Select setting = existing omit none. Choose Keep for comparison. Find excess exposures. Write down the reading and what one row represents.
Select setting = existing omit language. Read the labels as printed, keeping any numeric codes as text. Both cases use existing field allocation. The reading represents excess field exposures.

1. Identify the change in field removal. Give both values and the units or categories. Which features stay fixed?
2. What happened to excess_exposures? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate manual review cost for role changes. Which required task stops working when extra fields are removed?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect matrix.csv, tasks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
