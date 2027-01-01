# Which handoff should move earlier?

1. Start with one coordinator and deadline priority. Change only paperwork speed. Predict the busiest days.
2. Explain P01. The three paperwork days end at day 3. The worksheet arrives on day 2, so only one additional document day is binding.
3. Reproduce P01. Starting on day 3 uses days 3 and 4. Check launch.csv and note the deadline of 5.
4. Build one calendar column per coordinator. Mark complete files in a waiting list each morning. Keep ongoing assignments, skip closures and allocate remaining seats by the chosen rule. If a start precedes its readiness, check all prerequisite fields including zeros.
5. Reconstruct a fresh calendar using challenge.md and the input file alone.
6. Try a second closure. Count queue time before start separately from interrupted work.
7. Defend an intervention that protects late arrivals. Identify missing costs and whether faster paperwork actually helps.

Check yourself. Can P06 join? How many hours does P04 need? In the original single-coordinator deadline plan, which acceleration adds more on-time completions?

## First practice session · read a comparison
Open Experiment. Select setting = 1-target-0-base. Choose Keep for comparison. Find on time. Write down the reading and what one row represents.
Select setting = 1-target-0-docs. Read the labels as printed, keeping any numeric codes as text. Both cases use one coordinator, target priority and no outage. The reading represents projects on time.

1. Identify the change in paperwork readiness. Give both values and the units or categories. Which features stay fixed?
2. What happened to on_time? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include document correction time. Which applications lose review when a missing item is discovered near the deadline?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect startups.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
