## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/ops/README.md for assumptions and units. The original rebuild assignment below remains separate.

# RA-02 · From a budget to a defensible grant calendar

You are preparing a recommendation for the research committee. It can reserve up to $130,000 this quarter. The office has 84 coordinator hours in each of the next three months. Your task is to deliver a short list, a calendar and a fallback plan if files arrive late.

Use one session for steps 1–3, one for steps 4–6 and a separate day for step 7. Keep the first version of every calculation. Download the full project before beginning so that all files are in one folder.

## 1. Draw the decision before opening the answer

Open [proposals.csv](../../../projects/RA-02/proposals.csv) as a table. Copy letters A through H onto eight pieces of paper. On the front write cost, award, hours and the interval from ready to latest. On the back write only the research areas with a 1. Draw three boxes labeled month 1, 2 and 3.

Choose a combination you think will win. Record it before consulting the workbook. Sum internal requests and add coordinator hours separately. Flip the cards and write the distinct priorities on one line. Two grants covering access earn one access point. A nominal award is the amount the project would represent if funded. It cannot pay down the internal budget in this exercise.

## 2. Find a proposal that looks affordable but fails

Lay out A, B, C and G. Add their four costs. Now add the four hour requirements and compare with 3 × 84. A quick review might stop here.

Place A in the first box. Examine each of the other three deadlines. Cross out every month after the final deadline. How many usable hours are left across the permitted months? Try swapping the order. Before continuing, write one sentence explaining why adding more hours to month 3 would or would not help.

**Check.** All four tasks total 188 hours, and all must finish by month 2. Write the shortfall in the studio’s self-check. Keep the calculation because you will need it for the memo.

## 3. Test a replacement in the spreadsheet

Open a copy of the [grant workbook](../../../projects/RA-02/Grant-budget.xlsx). The decision appears in B8. Internal spending and nominal award appear in C8 and D8. I8 controls the budget, J8 the monthly cap. Rows 13–20 represent A through H. Use column H for extra months of paperwork delay, I for the chosen month and 0 in I for exclusion. Column J gives the earliest allowed month once the delay is included.

1. On the opening sheet write down the four selected IDs, their assignment months and the three loads in C25:C27. Verify one load by summing individual hours.
2. Row 40 counts selected grants per priority. Compare it with the five binary columns in [the source table](../../../projects/RA-02/proposals.csv). A positive value earns one point regardless of how many grants cover the topic.
3. Change J8 to 77. Locate the short month in E25:E27. Restore 84. Then leave I8 empty, observe the warning, enter zero and compare those two states. Restore $130,000.
4. Simulate delayed paperwork. Set H14, H15 and H17 to 1. These are B, C and E. Try moving B to month 2. Inspect both the row timing column and the monthly balance. A valid date in every row need not produce a feasible calendar.

To rebuild a sheet yourself, put the same fields in B through K. Use `=F13+H13` for the first valid month, `=SUMIF(I13:I20,">0",C13:C20)` for cost and `=SUMIF($I$13:$I$20,B25,$E$13:$E$20)` for booked hours when B25 contains month number 1. Copy that last formula down for months 2 and 3. Test at equality as well as one hour over.

## 4. Learn how to enumerate a decision

Label three smaller cards B, C and G. Starting with no cards, list every subset. Each card doubles the number of possibilities. You should have eight rows including the empty choice. Now calculate how many rows are needed for eight cards.

For each choice compute this ordering in sequence. Prefer more distinct research areas. For ties prefer more award dollars, then fewer internal dollars, then the alphabetically earlier list of IDs. Write the ranking down before calculating outcomes.

For a given group, list each grant’s permitted months. If B can start in 1 or 2 and C can start in 1 or 2, write the four possible ordered pairs. Add hours to the corresponding box and reject a pair if any box exceeds its cap. Stop at the first feasible assignment in ascending order. If all assignments fail, remove the group from the calendar comparison. Retain it for the budget comparison if it fits financially.

## 5. Translate the hand exercise to Python

Open [starter.py](../../../projects/RA-02/starter.py) in a text editor. Work on a copy. Run `python3 starter.py` from the project folder after each edit. A deliberate unfinished step stops execution until you implement it.

- For cost, loop through the rows and convert the internal request field from text with `int`.
- For coverage, loop over columns first, then test whether any selected row has the string "1". Count those columns.
- For validity, start with three zeros. For each grant add its delay to ready only when testing late files. Reject months outside its window. Add hours to position month minus one. Check the largest total against the monthly cap.

After the small checks pass, create a separate file. Use `itertools.combinations` for each group size from zero to eight. Use `itertools.product` on the separate month ranges. Remember that Python excludes the endpoint in `range(first, latest + 1)`. Store the first valid calendar for each successful group. Keep the total grant hours, cost and represented priorities alongside it.

## 6. Audit the complete study

Run the commands below from the original full project folder. Read the [analysis](../../../projects/RA-02/run.py) only after making your own attempt.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-results
```

Filter [decisions.csv](../../../projects/RA-02/results/decisions.csv) to the $130,000 and 84-hour setting. Expect six rows, three selection rules and two file conditions. Compare the original award column with retained_usd. If a selected portfolio fails, keep the greatest number of its grants that can be scheduled. Break ties with the original priority rule. Do not bring in an outside proposal during this recovery calculation.

Use [stress.csv](../../../projects/RA-02/results/stress.csv) to hold the timely calendar winner fixed and select the same budget and hours. Highlight the patterns where missed is positive. Identify which two letters appear in every highlighted pattern. Count the failures, then explain why this does not estimate their real-world probability.

## 7. Rebuild independently and brief the committee

On a different day open the [independent assignment](../../../projects/RA-02/challenge.md) in a blank folder with the two input files. Reconstruct the comparison. Predict the effect of raising available time from 107 to 108 hours before running it. Save both outputs and your first explanation.

Afterward compare your attempt with [the worked key](../../../projects/RA-02/answers.md). Write a one-page decision memo with your selected grants, monthly hours, unused dollars and the information you would request before committing. Use the [reference memo](../../../projects/RA-02/memo.md) and [manuscript](../../../projects/RA-02/G13.md) to check one paragraph against your numbers. Finally, explain to a colleague why a bigger nominal award can leave the office with a smaller deliverable portfolio.

## First practice session · read a comparison
Open Experiment. Select setting = base-0-0. Choose Keep for comparison. Find award usd. Write down the reading and what one row represents.
Select setting = base-16-0. Read the labels as printed, keeping any numeric codes as text. Both cases use base proposals and indivisible work. The reading represents nominal awards in USD.

1. Identify the change in prior commitment per month. Give both values and the units or categories. Which features stay fixed?
2. What happened to award_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Count coordinator hours in the busiest month. Does the calendar systematically exclude smaller teams with later file readiness?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect limits.json, proposals.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
