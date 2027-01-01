# Stress the original board purchase
1. Explore. Hold steady uptake at 80%, conversion at 55%, authority at $90k and $35k and no delay or downtime. Change only initial uptake from 20 to 30%.
2. Explain the distinction between acquiring a system and having staff use it. In the first year 18,000 tasks × 6 minutes ÷ 60 gives 1,800 available hours before adjustments.
3. Reproduce. Run `python3 -B continuation/finance/run.py /tmp/board-replay`. Filter HF-01.csv by your settings.
4. Rebuild with guidance. Copy the first-year row four times, dropping training and replacing adoption with the steady value. Apply the overtime cap after conversion. Discount each row and subtract capital once. If values match but winners differ, inspect gross authority.
5. Rebuild alone from the practice download. Compare your two decision flags with the original grid.
6. Extend. Give subscription its own downtime and find when it loses.
7. Defend. Describe exactly what evidence would justify paying upfront. Who loses service during downtime?
Check the purchase value at both initial levels, identify the effect of the $70,000 ceiling and explain a zero conversion result.

## First practice session · read a comparison
Open Experiment. Select initial = 0.2 · steady = 0.65 · months = 0 · downtime = 0 · conversion = 0 · capital = 90000 · annual = 35000. Choose Keep for comparison. Find purchase usd. Write down the reading and what one row represents.
Select initial = 0.2 · steady = 0.65 · months = 0 · downtime = 0 · conversion = 0.35 · capital = 90000 · annual = 35000. Read the labels as printed, keeping any numeric codes as text. Both cases use purchase uptake 20% then 65%, zero delay and downtime, $90,000 upfront and $35,000 annual authority. The reading represents discounted purchase value in USD.

1. Identify the change in share of released time converted to savings. Give both values and the units or categories. Which features stay fixed?
2. What happened to purchase_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Who can approve the year-zero outlay if the unit already meets its staffing budget? Check whether any saved time actually leaves payroll.

## If you get stuck
Use All settings to check lines 5 and 9, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect inputs.json. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
