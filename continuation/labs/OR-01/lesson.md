## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/ops/README.md for assumptions and units. The original rebuild assignment below remains separate.

# OR-01 · Build a simulator one clock at a time

Plan three 40-minute sessions. First use paper and a spreadsheet. Then automate the repeated work. Finally explain the result without the code open. Keep a dated copy of each attempt and write down one prediction before every comparison.

## 1 · Make a booking list

Download [cases.csv](../../../projects/OR-01/cases.csv). Import it into a spreadsheet as four numeric columns with headings in row 1. Save as a workbook under a new name. A row represents a scheduled procedure. Day one occupies rows 2 through 7. The positions in B must start at 1 again when A changes. Columns C and D give the time needed in the operating room and recovery bed separately.

1. Use `=COUNT(A2:A1024)` to count bookings and `=MAX(A2:A1024)` to find the last day. Count how many times position 1 appears. It should equal the number of days.
2. In a temporary column check row 3 with `=IF(A3=A2,B3=B2+1,B3=1)`. Fill through row 1024 and investigate any FALSE. Verify that the smallest values in C and D are positive.
3. Predict whether more space between bookings always reduces cancellations. Write one reason you might be wrong. Every scenario must begin with the same ordered lists.

## 2 · Follow the first two cases by hand

Draw a horizontal line for the room and another for one bed. Label the start zero. Begin with no extra buffer. Planned starts occur every 80 minutes.

1. Case one starts at zero. Mark its finish at 104. Recovery can begin immediately and lasts 178. Mark when the bed becomes free. Add 10 minutes after transfer to determine when the room becomes available.
2. The second booking was planned for minute 80. Its actual start must wait for the room. Add 68 procedure minutes. Compare that finish with the bed's release. Shade the interval when the procedure has ended but the room is blocked.
3. Apply the next 10 minutes of turnover only after transfer. The candidate for case three is the later of this room time and minute 160. First check whether it exceeds minute 410. If it passes, check whether it exceeds its own plan by more than 45 minutes. Cancel when either test fails. Erase no previous work and leave the clocks unchanged.

## 3 · Build a one-bed spreadsheet

Use a sheet with your four input columns A through D. Put a buffer value of 0 in T2. Add these headings and formulas in E through P. Row 1 contains text, so the first booking begins with both clocks at zero because B2 equals 1.

| Cell | Meaning | Formula |
| --- | --- | --- |
| E2 | Plan | `=(B2-1)*(80+$T$2)` |
| F2 | Room before | `=IF(B2=1,0,M1)` |
| G2 | Bed before | `=IF(B2=1,0,L1)` |
| H2 | Candidate | `=MAX(E2,F2)` |
| I2 | Status | `=IF(H2>410,"cutoff",IF(H2-E2>45,"late","done"))` |
| J2 | Finish | `=IF(I2="done",H2+C2,"")` |
| K2 | Transfer | `=IF(I2="done",MAX(J2,G2),"")` |
| L2 | Bed after | `=IF(I2="done",K2+D2,G2)` |
| M2 | Room after | `=IF(I2="done",K2+10,F2)` |
| N2 | Blocked | `=IF(I2="done",K2-J2,0)` |
| O2 | Delay | `=IF(I2="done",H2-E2,0)` |
| P2 | Overtime | `=IF(A2<>A3,MAX(0,M2-480),0)` |

Fill through row 7 first. Check the shaded interval from step 2 against N3. Confirm that both release clocks survive a cancellation. Then fill through row 1024. The last row of each day records overtime once. The final input row is followed by a blank day, so the same test works there.

Use `=COUNTIF(I2:I1024,"done")` for completed count and divide the sum of O by that count. Why would averaging all O cells understate delay among completed bookings?

## 4 · Add a second recovery bed

Duplicate the sheet. Use Q2 for bed two before the case with `=IF(B2=1,0,R1)`. In S2 choose a bed with `=IF(G2<=Q2,1,2)`. Update K2 to use `=IF(I2="done",MAX(J2,MIN(G2,Q2)),"")`.

Set L2 to `=IF(AND(I2="done",S2=1),K2+D2,G2)` and R2 to `=IF(AND(I2="done",S2=2),K2+D2,Q2)`. Fill the changed columns down. Each completed booking changes exactly one bed. Change T2 to 10. Count each cancellation reason and sum P. Explain how this differs from day one with one bed before running the whole grid.

## 5 · Translate the clocks into Python

Copy [starter.py](../../../projects/OR-01/starter.py) beside the input. Run `python3 -B starter.py` in a terminal in that folder. The file reads each day into an ordered list of pairs and prints the next unfinished task. In Python, a list starts at index 0. The first planned start is therefore index zero times the interval.

1. In play, store the room clock in ready and the bed clocks in free. Compute candidate as `max(plan,ready)`. Create a small dictionary per booking containing position, candidate, plan, status and prior clocks. Use `free.copy()` to save the current bed list without later edits changing it.
2. Handle cutoff before late. On cancellation append the event and use `continue` to skip resource updates. For a completion choose `bed=free.index(min(free))`, calculate finish, then transfer, then replace only `free[bed]`. Advance ready by turnover from transfer.
3. Return the event list and a dictionary of scheduled, completed, both reasons, cancelled, total blocked, total start delay and overtime. Test the first day against the sheet before looping over all days. Test candidate minute 410 and delay exactly 45. Both pass when the other rule also passes.
4. For the sensitivity replay build a new list with `[(p,cases[(i+1)%len(cases)][1]) for i,(p,q) in enumerate(cases)]`. The remainder operation wraps the final position back to the first. Check that every day's recovery total is preserved.

## 6 · Compare like with like

Loop over linked and rotated recovery, then beds 1, 2 and 3, then buffers 0, 5, 10, 15, 20 and 25. Retain all 200 daily rows for each combination. Keep the first day's event records. Save each table with `csv.DictWriter`, using the first dictionary's keys for the header and calling writeheader before writerows.

1. Add the daily counts before dividing. For the primary score calculate `(overtime+60*cancelled)/scheduled`. Repeat with 15 and 120. Divide cancellations by scheduled and multiply by 100. Divide blocked and overtime by scheduled. Divide delay by completed.
2. Within one bed count and pairing, plot overtime per scheduled booking on the horizontal axis and cancelled percentage on the vertical axis. Write the buffer beside each point. Mark a point as dominated if another is as low or lower on both axes and strictly lower on one.
3. For each buffer, align daily rows with zero-buffer rows for the same bed count and pairing. In a separate sheet enter scheduled counts in A2:A201 and daily differences in overtime plus 60 times differences in cancellations in B. In E2 compute `=SUM(B2:B201)/SUM(A2:A201)`. In C2 enter `=B2-$E$2*A2` and fill down. In E3 enter `=STDEV.S(C2:C201)/(AVERAGE(A2:A201)*SQRT(200))`. Calculate E2 plus and minus 1.96 times E3.
4. The interval describes simulated day variability under these rules. Using the same lists for both policies helps separate policy differences from lucky draws. A narrow interval cannot validate the rules themselves.

## 7 · Explain and rebuild

Write down the smallest score for each bed count, then find the policy with least overtime. Explain one difference using planned starts alone. Change the cancellation weight. Which comparisons survive? Check whether rotation changes your conclusion.

Save the data, formulas, code, table and a two-minute explanation. Compare with the [worked checkpoints](../../../projects/OR-01/answers.md), [event trace](../../../projects/OR-01/results/trace.csv) and [reference implementation](../../../projects/OR-01/run.py). The next day, begin the [independent assignment](../../../projects/OR-01/challenge.md) in a blank folder using only its brief and input. Include the new buffer before reopening your notes.

## First practice session · read a comparison
Open Experiment. Select setting = 1-0-0. Choose Keep for comparison. Find unresolved. Write down the reading and what one row represents.
Select setting = 1-0-5. Read the labels as printed, keeping any numeric codes as text. Both cases use one recovery bed and no carryover. The reading represents unresolved original bookings.

1. Identify the change in schedule buffer. Give both values and the units or categories. Which features stay fixed?
2. What happened to unresolved? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Include next-day slots displaced by a deferral. Which lists bear the longest delays under the same staffing limit?

## If you get stuck
Use All settings to check lines 2 and 3, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect cases.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
