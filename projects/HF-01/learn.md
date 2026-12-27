# HF-01 · Build a budget that can change your mind

**Your role.** You are preparing options for a fictional hospital finance committee. Your deliverable is a workbook or script, a one-page brief and a two-minute defense. Work in a personal folder. Use a blank spreadsheet first, then rebuild with Python if desired. Return to the [answer key](answers.md) only after recording each prediction.

## 1 · Explore the decision

A bed board displays which beds are available. It may replace coordination calls. Equipment is paid today from a capital budget. Annual fees and training come from an operating budget. A released hour can be redeployed without reducing a single paycheck.

1. Open the [investment calculator](calculator.html). With capital of $70,000 and annual operating capacity of $35,000, predict the affordable investments before looking at the NPV column.
2. Set conversion to 35%, then 75%. Record what changed and what stayed fixed. Reset the calculator.
3. Move capital to exactly $88,000. Explain why a decision can change without any change in the financial return of either option.
4. Save a sentence defining what counts as a cash saving. Explain who would need to confirm it.

## 2 · Trace one task into the budget

Open the [input file](inputs.json). Read a decimal such as 0.55 as 55%. Adoption is the share of tasks using the board. Conversion is the fraction of released hours that actually reduces paid overtime. Do not multiply by either percentage twice.

For year 1, start with 18,000 tasks, six minutes released per adopted task and 50% adoption. Convert to hours by dividing minutes by 60. Multiply by 55% conversion, cap at 1,000 hours and value each avoided hour at $50. For subscription, subtract a $30,000 fee and $4,000 training. Record your answers in hours and dollars. Why is the equipment payment absent from this year?

## 3 · Reproduce the reference before modifying it

Open [annual flows](results/budget.csv) and filter to base and subscribe. Compare your year 1 row. Distinguish year 0 from year 1. Open [named decisions](results/decisions.csv), find the same scenario and inspect the two budget margins. A negative margin is a shortfall.

For code reproduction, place [run.py](run.py), [inputs.json](inputs.json) and [the tests](test_budget.py) in HF-01 with its original results folder and calculator. Use the repository copy for tests. From a terminal opened in that folder, run the following. On Windows substitute `py -3` for `python3`. The commands require Python 3.9 or later, without external packages.

```sh
python3 --version
python3 -B -m unittest discover -v
python3 run.py --output my-run
```

The run writes four CSVs into my-run. If working from just the offline file, the two files run.py and inputs.json suffice for the final command. Compare your outputs with the four linked reference tables. Record the version, run command and any differences.

## 4 · Reconstruct the calculation

### A. Make a six-row spreadsheet

Create an empty sheet. Enter these assumptions in columns K and L, using K for the name and L for the value. Type rates as percentages. Use dollars without currency symbols in formulas.

| Row | K | L for subscription |
| --- | --- | ---: |
| 2 | Annual tasks | 18000 |
| 3 | Minutes per task | 6 |
| 4 | First-year uptake | 50% |
| 5 | Later uptake | 80% |
| 6 | Conversion | 55% |
| 7 | Available overtime hours | 1000 |
| 8 | Cost per avoided hour | 50 |
| 9 | Capital | 5000 |
| 10 | Annual fee | 30000 |
| 11 | Training | 4000 |
| 12 | Discount rate | 5% |
| 13 | Capital limit | 70000 |
| 14 | Operating limit | 35000 |

Enter the headings below in A1 through I1. Enter years 0 through 5 in A2 through A7. Type the remaining formulas in row 2 and fill them down to row 7. A dollar sign locks a reference as you fill. Commas separate arguments in this example.

| Column | Heading | Formula in row 2 |
| --- | --- | --- |
| B | Adoption | `=IF(A2=0,0,IF(A2=1,$L$4,$L$5))` |
| C | Hours released | `=$L$2*$L$3*B2/60` |
| D | Hours avoided | `=MIN(C2*$L$6,$L$7)` |
| E | Savings | `=D2*$L$8` |
| F | Capital | `=IF(A2=0,$L$9,0)` |
| G | Gross operating | `=IF(A2=0,0,$L$10+IF(A2=1,$L$11,0))` |
| H | Net | `=E2-F2-G2` |
| I | Present value | `=H2/(1+$L$12)^A2` |

1. In H8 enter `=SUM(H2:H7)`. In I8 enter `=SUM(I2:I7)`. Show cents. Keep full precision in all intermediate steps.
2. In I9 enter `=AND(F2<=L13,MAX(G2:G7)<=L14)`. This tests affordability before subtracting savings.
3. Duplicate the sheet for purchase. Change L9 to 88000 and L10 to 8000. Manual is a third option with zero incremental flows. Rank only eligible options by rounded I8. Break ties in the order manual, subscription, purchase.
4. Test L6 at 0% and 100%. At which point does the overtime ceiling bind in years 2–5? Reset L6 to 55%.

### B. Rebuild the full experiment in Python

In a new folder save [starter.py](starter.py) and [inputs.json](inputs.json) under those exact names. Open starter.py in a plain-text editor. Run `python3 starter.py` before and after each change. Each unfinished function reports what is left. Replace each `raise NotImplementedError` with your logic. The scaffold intentionally omits the solution.

1. In annual_cash, return zero for manual. For other options read `p["options"][option]`. Return negative equipment cost for year 0. For years 1 through 5 translate spreadsheet columns B through H using `min` for the overtime ceiling. Verify the three annual checks.
2. In npv, loop over `range(6)`, divide each net flow by `(1 + p["discount_rate"]) ** year`, and sum. Do not round each flow.
3. In choose, start with manual at zero. In subscription then purchase order, skip a contract if capital exceeds the limit or annual fee plus training exceeds the operating limit. Compare values rounded to cents and replace the leader only for strict improvement.
4. For the seven named cases, copy the base dictionary each time and update with one entry from overrides. Keep a separate result for the unchanged base. Save annual and summary rows with the keys shown in the reference CSVs. Verify 7 × 3 × 6 annual rows.
5. In factorial, nest loops over uptake pairs (0.50, 0.80) and (0.25, 0.65), capital limits 70000, 88000 and 90000, operating limits 30000 and 35000, then `range(0,101,5)`. Convert the final integer to a fraction with division by 100. Create a fresh scenario per combination and yield the winner. Save the two investment values and eligibility flags in a separate table keyed by the four assumptions.
6. For each affordable contract, test conversion 0 then 1. If the first already breaks even, return 0. If the second loses money, mark unreachable. Otherwise set low to 0 and high to 1. Test their midpoint in the unrounded NPV function. A negative result moves low up. Otherwise move high down. Repeat 50 times. Record high as a percent. Group by the first three axes, take the smallest available break-even, and find the first positive grid winner. Leave both missing when no investment qualifies.
7. Match your outputs to the [252 decisions](results/grid.csv) and [12 switch groups](results/switches.csv). Reconcile every differing row before trusting totals. Plot conversion horizontally and NPV vertically for the expected and slow subscription paths. Mark zero and label which curves are affordable.

## 5 · Rebuild independently

Close the calculator, guide, scripts and answers. Use the [independent brief](challenge.md) to construct a different contract from a blank file. Keep a copy of your first attempt. Name one mistake that a simple positive-return check would fail to detect.

## 6 · Extend one assumption

Write a prediction before testing. Replace equal uptake with a slower purchase rollout, or add a one-time integration charge. Record exactly which year, budget and option change. Keep the comparison scenario fixed, draw a second decision threshold and explain whether the original purchase advantage still cancels shared benefits.

## 7 · Defend an original result

Write your own question about converting small time savings into paid hours avoided. Describe what a counterexample would look like. Submit your code or workbook, input definitions, tests, graph and memo. In two minutes, explain affordability, the difference between the first positive grid setting and the exact threshold, and what payroll evidence you still lack. Use the [worked checks](answers.md) to assess your submission.
