# Can families get home in time?
1. Explore. Test middle and late, 45 minutes and zero delay. Compare greedy and optimized placements.
2. Explain. F8 can start at minute 120, finish at 165 and arrive home at 185 before minute 200. Starting at 180 fails the same test.
3. Reproduce. Run `python3 -B run.py family-copy` from coordination. Compare F6 and F8 in SP-05-trace.csv.
4. Guided rebuild. Subtract return and duration from the home deadline. Cross out starts outside each family's interval. Assign once per family. Try moving flexible households later to restore access.
5. Alone. Reconstruct both schedules from raw inputs. Verify no window exceeds three places.
6. Extend. Change the tie rule. Compare excluded households and travel burden.
7. Defend. Present a schedule under a 45-minute bus delay and explain what the script leaves out.

Check yourself. Can F4 finish even at the early start? Who moves in the first example? Does eligibility guarantee a place?

## First practice session · read a comparison
Open Experiment. Select setting = early + middle 45min bus +0. Choose Keep for comparison. Find unplaced. Write down the reading and what one row represents.
Select setting = early + middle 45min bus +45. Read the labels as printed, keeping any numeric codes as text. Both cases use early and middle starts with 45-minute service. The reading represents unplaced families.

1. Identify the change in bus arrival delay. Give both values and the units or categories. Which features stay fixed?
2. What happened to unplaced? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include accessible transport slots. Which request loses placement under the first-available rule?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect families.csv, windows.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
