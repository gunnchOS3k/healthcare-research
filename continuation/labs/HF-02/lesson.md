# When can the schedule pay for itself?
1. Explore. Select half uptake, 55% conversion, no delay or downtime, 1,000 hours of overtime. Guess the effect of losing six months. Change only months.
2. Explain. A saved minute frees capacity. It reduces payroll only when a paid shift can actually be shortened. At full-year half uptake, 1,800 × .50 = 900 hours released and 900 × .55 = 495 hours avoided. Compare this with the available paid pool.
3. Reproduce. From the private root run `python3 -B continuation/finance/run.py /tmp/jordan-contracts`. Open HF-02.csv. In cash.csv, case_id 1 corresponds to the first data row. Check the first and last discounted balances for one chosen setting.
4. Rebuild with guidance. Put year, active fraction, hours released, paid hours, net, present value and balance across a sheet. Begin at −18,000. For year one use (12 − delay)/12 and later use 1. Multiply available hours by uptake, fraction and uptime. Apply MIN to converted hours and the annual cap. Multiply by 50 and subtract 14,000 plus training in year one. Divide by 1.05 raised to the year and add to the previous balance. If the first full-year net differs from 6,750 check the training row. Bisect conversion between zero and one after testing both endpoints.
5. Work alone. Download the blank kit, hide the sheet and rebuild using only the terms and instructions. Explain how to detect unreachable break-even without a solver.
6. Extend. Charge training at signing in a separate version. Predict which comparison will change before running it.
7. Defend. Present the budget and value decisions separately. What if night staff keep the same paid hours even when scheduling takes less time?
## Check yourself
What is first-year gross expenditure apart from capital? How much does half-year delay change three-year value here? Which limit prevents a return when only 250 hours are available?

## First practice session · read a comparison
Open Experiment. Select uptake = 0.25 · months = 0 · downtime = 0 · conversion = 0 · overtime h = 250. Choose Keep for comparison. Find npv usd. Write down the reading and what one row represents.
Select uptake = 0.25 · months = 0 · downtime = 0 · conversion = 0.25 · overtime h = 250. Read the labels as printed, keeping any numeric codes as text. Both cases use 25% uptake, no delay or downtime and 250 annual overtime hours. The reading represents net present value in USD.

1. Identify the change in share of time converted to savings. Give both values and the units or categories. Which features stay fixed?
2. What happened to npv_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include license fees during rollout. Would slower adoption by a small unit delay repayment past the contract?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect terms.json. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
