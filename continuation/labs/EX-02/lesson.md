# A finite battery
1. Explore. Which service fits every hour alone? Compare hourly kW with available kWh.
2. Explain. Printing plus booking takes three kWh over one hour and earns four points across two service-hours.
3. Reproduce. From energy run `python3 -B run.py outage-copy`. Match EX-02.csv.
4. Guided rebuild. List every subset including empty. Start with zero spent. Extend feasible schedules hour by hour, keeping the best score and tie sequence at each cumulative energy. Compare final schedules. If totals differ, check the hourly ceiling separately.
5. Alone. Use only inputs and challenge. Shade a six-hour grid.
6. Extend. Require help in the first hour and compare lost points.
7. Defend. Justify who sets priorities and what evidence of unmet need would overturn them.

Check yourself. What limits the hot 40 kWh case? What changes at 20 kWh? Does maximizing points guarantee continuous help?

## First practice session · read a comparison
Open Experiment. Select setting = regular 12kWh hours. Choose Keep for comparison. Find service hours. Write down the reading and what one row represents.
Select setting = regular 12kWh points. Read the labels as printed, keeping any numeric codes as text. Both cases use regular profile and 12 kWh. The reading represents service hours.

1. Identify the change in allocation objective. Give both values and the units or categories. Which features stay fixed?
2. What happened to service_hours? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price energy per supported hour. Which service loses coverage when the priority is points instead of hours?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect capacity.csv, services.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
