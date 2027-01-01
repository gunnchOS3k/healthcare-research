# A phone workshop

1. Explore. Open workshop.html in outreach. Work through the three cards.
2. Explain. Decimal kilobytes times eight gives kilobits. At 100 kbps a 75 kB page transfers in six seconds. Setup raises the total to eight.
3. Reproduce. Run `python3 -B run.py --output replay` in outreach. Locate the 35-second schedule retry in fallback.csv.
4. Guided rebuild. Calculate setup and full transfer first. Add half a transfer, another setup and the retry pause only where specified. Treat no connection as blocked.
5. Independent. Use tasks.csv to recreate the cases. Keep actual workshop observations separate.
6. Extend. Double setup time. Recheck the two formats.
7. Defend. Propose a fallback available without mobile data or a printer.

## Self-check
1. At 100 kbps what does the standard schedule cost in seconds without interruption?
2. What happens on retry at 35 seconds?
3. Can compact design cover total loss of service?

## First practice session · read a comparison
Open Experiment. Select setting = 100 kbps Standard limit 35 retry None. Choose Keep for comparison. Find blocked. Write down the reading and what one row represents.
Select setting = 100 kbps Standard limit 35 retry Schedule. Read the labels as printed, keeping any numeric codes as text. Both cases use 100 kbps, standard pages and a 35-second limit. The reading represents blocked tasks.

1. Identify the change in retry pattern. Give both values and the units or categories. Which features stay fixed?
2. What happened to blocked? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Estimate data use and waiting time per task. Can a person on a slower connection finish the essential steps?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect tasks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.

## Reading the export
In locator_s, schedule_s, preparation_s, total_s, the value −1 is a status code. Offline. Leave it out of arithmetic and state how many cases you excluded.
