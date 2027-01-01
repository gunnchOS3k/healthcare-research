# Service floors

1. Explore. At 800 dollars and no teaching, change the floor from zero to one.
2. Explain. Opening C for one visit costs 150 dollars and takes three hours including setup. Two C visits take five hours.
3. Reproduce. In planning run `python3 -B run.py --output replay`. Inspect allocations.csv for one visit per district.
4. Guided rebuild. Make three columns containing all whole combinations up to capacity. Multiply visits by district costs and sum. Do the same for hours, adding setup once per active district. Filter for budget, time and floor before sorting.
5. Independent. Rebuild from the blank kit. Save the first infeasible case and reason.
6. Extend. Change the C setup assumption. Redraw the maximum visits against budget.
7. Defend. Propose a different tie rule and identify which district could lose.

## Self-check
1. What does one visit everywhere cost?
2. What does that floor sacrifice at 800 dollars?
3. Can more money always fix an infeasible choice?

## First practice session · read a comparison
Open Experiment. Select setting = USD 500 teach 0 floor 0. Choose Keep for comparison. Find visits. Write down the reading and what one row represents.
Select setting = USD 500 teach 0 floor 1. Read the labels as printed, keeping any numeric codes as text. Both cases use $500 budget and no reserved teaching hours. The reading represents total visits.

1. Identify the change in minimum per district. Give both values and the units or categories. Which features stay fixed?
2. What happened to visits? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Reconcile setup time with protected teaching. Which district loses the next appointment when a minimum is imposed?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect districts.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In visits, visits_lost, the value −1 is a status code. Infeasible. Leave it out of arithmetic and state how many cases you excluded.
