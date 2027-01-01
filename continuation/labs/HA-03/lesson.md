# What does protection cost?

1. Explore results.csv at 300 m with standard crews. Start with eight early requests and increase by one. Record your prediction first.
2. Explain why a departure alone cannot admit someone. I01 leaves at 490. With 45 minutes of cleaning, room 1 becomes available at 535.
3. Reproduce the first early request at 540. Under pooling the room is ready. Protection keeps both the first and second free rooms unassigned until another opens. Verify in episodes.csv.
4. Make a minute ledger. Finish scheduled cleans, admit eligible requests, append departures using placement plus stay plus the longer task. Schedule cleans in departure order. Count occupied, dirty, cleaning and clean rooms after each transition. Check census.csv and price the crew shifts in accounts.csv.
5. Rebuild independently from both input files and challenge.md.
6. Move coverage to 10 and 17 with the same shift lengths. Recompute the first divergence. Then add 12 minutes to every transport duration.
7. Propose another release rule and defend the trade between early and late waiting.

Checks. How many spare rooms exist initially? Which placement time leaves 465 minutes of overnight waiting? Does protection always help late requests? If totals differ, check the 19:00 priority and same-minute completions.

## First practice session · read a comparison
Open Experiment. Select early = 11 · roster = standard · metres = 300. Choose Keep for comparison. Find pool board. Write down the reading and what one row represents.
Select early = 12 · roster = standard · metres = 300. Read the labels as printed, keeping any numeric codes as text. Both cases use standard roster, 300 metres and pooling. The reading represents overnight boarders.

1. Identify the change in early requests. Give both values and the units or categories. Which features stay fixed?
2. What happened to pool_board? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge the unused reserved bed for the hours it sits empty. Which arrival group pays for protection at night?

## If you get stuck
Use All settings to check lines 46 and 50, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect discharges.csv, requests.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
