# Counting time across sites
1. Explore. Diagram each origin's local queue before allowing travel.
2. Explain. With B free and one-hour travel, request two can start at B at hour one instead of A at hour three. B is now booked through hour four.
3. Reproduce. From preparedness run `python3 -B run.py network-copy` and match OR-05.csv.
4. Guided rebuild. Track two slot clocks and one optional return clock. Include travel exactly once. For each comparison align initial conditions. Negative savings call for inspecting B's later waits.
5. Alone. Recreate 24 paths. Document who gains and loses.
6. Extend. Use three simultaneous A requests with durations ten, one and one. Test two-hour one-way transport.
7. Defend. How would you question a proposal reporting only average network savings?

Check yourself. What does sharing save with B initially free and a one-hour trip? How much extra wait falls on B? What changes at four hours of travel?

## First practice session · read a comparison
Open Experiment. Select setting = block 0 trip 1 local. Choose Keep for comparison. Find saved h. Write down the reading and what one row represents.
Select setting = block 0 trip 1 simultaneous. Read the labels as printed, keeping any numeric codes as text. Both cases use B available at hour zero and one hour each way. The reading represents total waiting hours saved.

1. Identify the change in routing. Give both values and the units or categories. Which features stay fixed?
2. What happened to saved_h? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include the workload shifted to the receiving team. Who faces the longest delay after the transfer?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
