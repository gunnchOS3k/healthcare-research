## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/ops/README.md for assumptions and units. The original rebuild assignment below remains separate.

# EX-01 · Follow a bay from departure to reuse

Your board chair sees room for one more staffed bay in the budget. The turnaround lead says the team cannot prepare rooms fast enough. Your task is to decide which constraint matters, then show why a correct expense total can coexist with an impossible work schedule.

**Prepare.** Use paper, then a spreadsheet or Python 3.9 or newer. Set aside one session for the four-visit sketch, one for the full simulation and another for an independent attempt. Save the [assignment](../../../projects/EX-01/challenge.md) for that last session. Keep a log with columns for prediction, calculation, observation and revision.

## 1. Separate three clocks

Sketch five boxes in sequence. Label them arrival, intake, wait for a bay, observation and departure. Beneath departure, draw a separate arrow through reset to ready. The person leaves at departure. The room remains occupied until ready. Mark the two lines where people wait and the separate line where rooms wait for workers.

Open [assumptions.json](../../../projects/EX-01/assumptions.json). Copy the starting counts and shift prices. Write a prediction for 10-minute and 20-minute resets. Decide in advance whether you are trying to minimize patient waiting or the time the last worker goes home. The reference study prioritizes average waiting and reports overrun alongside it.

## 2. Draw a small schedule

Use two desks, two bays and one worker. Four visits arrive at minute zero. Each intake takes one minute, each observation ten and each reset five. Lower numbers go first on ties. Work from left to right on graph paper.

1. Draw a row for each desk. Assign visits 1 and 2 from minute 0 to 1, then place 3 and 4. Write each intake end below the timeline.
2. Draw two bay rows. Visits 1 and 2 enter at minute 1. Add ten minutes. At that instant both bays need a reset.
3. First try a separate flow model, called split. Start both resets immediately. Circle the five minutes for which you need more workers than you paid for.
4. Redraw with a single worker. Give bay 1 the first reset. Start the next reset at the later of the departure and the worker’s next free minute. Label this version linked.
5. Bring in the remaining visits as each bay opens. Continue until the last reset finishes. Write the mean wait and final ready time for both drawings. Check only this part in the [worked answers](../../../projects/EX-01/answers.md).

## 3. Turn the drawing into formulas

In a blank sheet put these headers in A through J. Use one row per visit. After entering your times, fill the formulas down. The last column tracks room delay before the reset begins.

| Column | Field | How to fill row 2 |
| --- | --- | --- |
| A | Arrival | Input |
| B | Intake start | Later of arrival and assigned desk availability |
| C | Intake end | Add intake duration to B2 |
| D | Bay start | Later of C2 and the bay’s prior ready time |
| E | Departure | Add observation duration to D2 |
| F | Worker free | Read off the worker row of your timeline |
| G | Reset start | Linked uses `=MAX(E2,F2)`. Split uses `=E2`. |
| H | Ready | For the sketch use `=G2+5` |
| I | Visit wait | `=(B2-A2)+(D2-C2)` |
| J | Room delay | `=G2-E2` |

Use `=AVERAGE(I2:I5)` and `=MAX(H2:H5)`. A worker may begin the next task at the exact minute another ends. When observing departures in a larger file, sort them by departure before assigning resets. Row order by arrival can give the wrong worker schedule.

## 4. Build one real-sized synthetic day

Open [arrivals.csv](../../../projects/EX-01/arrivals.csv). Filter demand to usual and day to 1. Expect 28 rows. Keep arrival, intake and observation as numbers with full precision. Visit IDs repeat across days. Save the three-part key. Switch to surge briefly and confirm that extra visits appear after the original rows. Sort by numeric arrival, then visit, before processing either group.

In a copy of [starter.py](../../../projects/EX-01/starter.py), replace one unfinished function at a time. Run `python3 starter.py` after each edit. Use the sketch for the two timing functions. The third function needs shift counts times prices plus one $8 kit per visit. Each assertion checks a hand calculation.

Next open a new program. Build three lists of resource availability times, initialized to zero. A list of pairs such as `[(0,1),(0,2)]` lets `min` pick the earliest time and then the lowest ID. Keep the ID when replacing a time. Implement the following passes.

1. Sort arrivals. Select the earliest desk. Calculate intake start and end, replace the desk’s free time and store a transfer record. Sort those records by intake end and visit ID.
2. For each transfer choose an unused bay first. Once every bay has been used, take the earliest departure, breaking ties by bay number. Reset that bay, using the earliest worker if linked. Finish the previous visit’s ledger row with the reset times. The duration is constant within a run, so the first departure receives the first available reset and finishes no later than later departures.
3. Place this visit at the later of its intake end and the bay’s ready time. Add its observation duration. Store its departure and a pointer to the new ledger row. After the final transfer, process every outstanding reset in departure order.
4. Trace usual day 1 at 15 minutes with seven bays. Compare visits 1 and 2 in [the sample ledger](../../../projects/EX-01/results/ledger.csv). Their departure order differs from their visit order. Explain the delay for the first bay.

## 5. Check your accounts before comparing plans

Create one audit row for the day. Count departures up to and including minute 600, then departures after 600. Their sum must match distinct input IDs. Subtract minute 600 from the last ready time, using zero if negative. This measures elapsed overrun. It cannot tell you how many people worked overtime.

Write one expense list with a row per shift and another with one kit per visit. Compare its total with `300*desks + 400*bays + 200*workers + 8*visits`. Only the first three terms are subject to the $3,600 cap. Deliberately duplicate a visit. A correct check should stop before you compare outcomes.

To audit simultaneous work, list +1 at each reset start and −1 at each ready time. Sort by time, placing −1 first in a tie. Take the largest running sum. Compare that peak with the roster. A linked schedule with a peak above the roster needs correction.

## 6. Run the complete comparison

From your copy of the full project, run these commands in the folder with run.py.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-results
python3 run.py --cap 3500 --output lower-budget
```

Use [daily.csv](../../../projects/EX-01/results/daily.csv) to check 40 days for each combination. In a pivot table select usual demand and a 15-minute reset. Put plan on rows, model on columns and average wait in values. Compare your pivot to [summary.csv](../../../projects/EX-01/results/summary.csv). Average the daily means equally. Using the grand total of waiting divided by visits would give busy days more weight.

Within each model discard over-budget plans and choose the lowest wait. For equal waits choose lower payroll. Now put both selected plans through the linked model. In separate columns align daily waits by day number. Subtract linked choice from split choice using these two linked columns. For differences in D2:D41, use `=AVERAGE(D2:D41)` and `=STDEV.S(D2:D41)/SQRT(COUNT(D2:D41))`. Count the positive and negative days. Compare [decisions.csv](../../../projects/EX-01/results/decisions.csv). Report which plan wins and whether it wins every day.

## 7. Defend the result without the solution

Before opening the lower-budget output, cross out any plan over $3,500 on paper. Predict the choices at 10 minutes. Compare the new decisions with your prediction and explain one unexpected result. In a separate copy, add 12 to the reset_minutes list alongside the three original settings, run again and inspect overrun as well as wait.

Close all reference files. Another day, take only the independent kit and rebuild. Keep your first output and a record of mismatches. Finally, compare your recommendation with the [memo](../../../projects/EX-01/memo.md) and trace one paragraph of [A01](../../../projects/EX-01/A01.md) to your own calculations. Explain which capability is still missing before anyone could call this a live hospital twin.

## First practice session · read a comparison
Open Experiment. Select setting = 1-base-10. Choose Keep for comparison. Find gap min. Write down the reading and what one row represents.
Select setting = 1-base-15. Read the labels as printed, keeping any numeric codes as text. Both cases use demand 1× and base plan. The reading represents mean wait difference in minutes, linked minus parallel.

1. Identify the change in reset time. Give both values and the units or categories. Which features stay fixed?
2. What happened to gap_min? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Charge the shared worker once. Would a second bay still help visitors arriving near close if the reset queue grew?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect arrivals.csv, assumptions.json. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
