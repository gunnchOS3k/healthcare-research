## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/people/README.md for assumptions and units. The original rebuild assignment below remains separate.

# HQ-05 · Learn to challenge a passing score

Set aside two 40-minute sessions and a separate rebuild. Make a personal working folder. Download [weeks.csv](../../../projects/HQ-05/weeks.csv) and [audit.csv](../../../projects/HQ-05/audit.csv). Use only the fictional rows provided. Write your prediction before calculating.

## 1 · Experience a process review

Sketch the administrative sequence on paper. Start with an eligible form, then entry, reminder, review and handoff. The first change inserts an extra prompt. The second combines duplicate prompts. Mark where an employee could fill a field incorrectly even though the form looks complete. Which metric could miss that problem?

## 2 · Define what counts

1. Create a blank sheet named Weeks. Import weeks.csv into A1:E13. Paste the four audit records, without their header, into A14:F17. Set F1 to invalid_complete. Leave F2:F13 blank because those forms were never audited. Check that week 14 has a measured zero.
2. Use columns A–F for week, phase, eligible forms, complete forms, total minutes and invalid completed forms. Confirm weeks 1–16 occur once in order. Counts must be nonnegative, eligible positive and invalid no larger than complete.
3. In G2 use `=D2/C2` and format as a percentage. In H2 use `=E2/C2` and display two decimals. In I2 use `=IF(ISNUMBER(F2),(D2-F2)/C2,"")`. Format as a percentage and fill all three formulas through week 16.
4. Graph week against G and I on one chart with gaps where audits are missing. Graph week against H on another. Mark the changes after weeks 4, 8 and 12. Avoid connecting missing audits to zero. Write what changed and what the chart cannot explain.

## 3 · Reproduce the first two cycles

Create a tab named Score. Enter the phase labels baseline, prompt, revised and followup in A2:A5. Use these expressions and fill down. Keep full precision in the calculations.

| Cell | Formula | Meaning |
| --- | --- | --- |
| B2 | =SUMIF(Weeks!$B$2:$B$17,A2,Weeks!$C$2:$C$17) | Eligible forms |
| C2 | =SUMIF(Weeks!$B$2:$B$17,A2,Weeks!$D$2:$D$17) | Filled forms |
| D2 | =SUMIF(Weeks!$B$2:$B$17,A2,Weeks!$E$2:$E$17) | Total minutes |
| E2 | =C2/B2 | Completion as a percentage |
| F2 | =D2/B2 | Minutes per form |
| G2 | =F2-$F$2 | Additional minutes |
| H2 | =AND(E2>=95%,G2<=1) | Both targets met |

Sum the four baseline minute totals by hand and divide by the combined eligible count. Which of the first two changes meets the rule? Explain why averaging the four weekly percentages can give a different result when week sizes differ.

## 4 · Audit the follow-up

1. In Score cell I5 subtract the sum of Weeks F14:F17 from C5 and divide the result by B5. Compare this with the unadjusted percentage in E5. Keep G5 as the original processing change.
2. Calculate how many filled forms could fail the check before the result falls below 95%. Do this before consulting [the reference scorecard](../../../projects/HQ-05/results/phases.csv). The content audit is a separate check. Adding its three invalid forms to an assumed three-form loss would count them twice.
3. Write one Plan–Do–Study–Act entry for each cycle. State the prediction, change, result, unintended burden and next action. Use the [IHI worksheet](https://www.ihi.org/library/tools/plan-do-study-act-pdsa-worksheet) as a method reference.

## 5 · Rebuild the stress tests

1. **Decision thresholds.** Place 90%, 95% and 97% down a new sheet in A2:A4. Put allowances 0, 0.5, 1 and 4 across B1:E1. Use `=AND(Score!$E$4>=$A2,Score!$G$4<=B$1)` and fill across and down. Repeat for Score rows 3 and 5. These are alternative policies on the original counts.
2. **Week omissions.** For each test period, remove each of its four weeks in turn. Subtract that week's complete, eligible and minute totals before dividing. Restore all weeks after each run. Then keep the test period intact and remove each baseline week in turn from the reference. Record which omissions change the verdict. Do not delete weeks from the source.
3. **Audit and untracked time.** For each test period, place 0–5 hypothetical reclassifications in A2:A7 and 0, 0.25, 0.5, 0.75 and 1 extra minutes per eligible form in B1:F1. For the revised period enter `=AND((Score!$C$4-$A2)/Score!$B$4>=95%,Score!$G$4+B$1<=1)`. Fill the rectangle, then repeat with rows 3 and 5. Keep the denominator fixed. Describe the margin before either target fails.

## 6 · Translate into code

Place [starter.py](../../../projects/HQ-05/starter.py) beside both inputs. Run `python3 starter.py` from that directory and work through one unfinished function per run.

1. In summarize use total for eligible, complete and total_minutes. Return the percentage on a 0–100 scale and the mean minutes.
2. In passes subtract lost forms before dividing and add extra minutes after calculating the mean. Compare both constraints inclusively. Test a value exactly at each limit.
3. In omission_count iterate through the original weeks and the test weeks together. For each, build two lists excluding that week number, recalculate baseline minutes and count a success only when both measures pass.
4. Use nested loops over the three threshold choices and four allowances, then over six loss counts and five time increments. Save the inputs and verdict of each combination as a dictionary. Write rows with csv.DictWriter and compare the 36, 24 and 90 rows of the three stress files against [the file guide](../../../projects/HQ-05/README.md).
5. Compare weekly and phase results with the [reference program](../../../projects/HQ-05/run.py) only after saving your attempt. Run `python3 run.py --output scratch` for a separate copy. Recheck any decision that changes after rounding.

## 7 · Extend and defend

Choose one new assumption about who absorbs extra review work. Specify the amount and the affected denominator before calculating. What change in verified completion would be worth that burden under your proposed rule? Write a short decision for a director, a different explanation for a process team and one question for a reviewer.

Start a fresh attempt with [the independent brief](../../../projects/HQ-05/challenge.md). [Worked checks](../../../projects/HQ-05/answers.md) are available when ready.

## First practice session · read a comparison
Open Experiment. Select setting = Detect all, 2 min per alert. Choose Keep for comparison. Find verified pct. Write down the reading and what one row represents.
Select setting = Miss every 2, 2 min per alert. Read the labels as printed, keeping any numeric codes as text. Both cases use 2 minutes per alert. The reading represents verified percent, change in percentage points.

1. Identify the change in error detection. Give both values and the units or categories. Which features stay fixed?
2. What happened to verified_pct? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price the second reader. Would the gain survive verification among the busiest shifts where recording time is scarce?

## If you get stuck
Use All settings to check lines 2 and 5, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect audit.csv, weeks.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
