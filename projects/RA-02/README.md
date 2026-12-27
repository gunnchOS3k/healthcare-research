# RA-02 · Which research grants can actually start?

A fictional academic medical center has one quarter to start a set of proposals. The committee wants broad research coverage within an internal budget and limited coordinator hours. The proposals borrow subjects from the portfolio. None represents a live application, real award or institutional commitment.

Begin with the [learning guide](learn.md) and [editable grant workbook](Grant-budget.xlsx). Save a new copy before changing it. The workbook checks a chosen schedule. The Python analysis searches all possible grant selections and eligible start months. The [assignment](challenge.md) works with inputs alone. Compare the [worked checks](answers.md), [memo](memo.md) and [G13 draft](G13.md) after saving your calculations.

## Run the model

Python 3.9 or newer and its standard library are sufficient. These commands run from the full project folder.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-results
```

The [tests](test_grants.py) compare every feasible set with a second search in reverse order, check grant windows and monthly totals, and verify the supplied workbook snapshot. Use the original workbook for testing. To try other inputs, copy the two input files to a folder named variation, edit the copies and run `python3 run.py --inputs variation --output variation-results`. The model assumes three months. It is designed for small sets because each additional proposal multiplies the combinations.

## Input dictionary

| Field in [proposals.csv](proposals.csv) | Meaning |
| --- | --- |
| id, project | Unique uppercase letter and short fictional title |
| internal_usd, award_usd | Institutional commitment and nominal external award in dollars. Neither amount is net income. |
| hours | Coordinator hours needed in one indivisible block within the start month |
| ready, latest | First possible start month and last allowed month, inclusive, counting from one |
| late_by | Months added to readiness in the delayed scenario. Deadlines remain fixed. |
| access, operations, workforce, informatics, methods | A 1 credits that research area. Count distinct areas across the portfolio. |

[limits.json](limits.json) sets quarterly budgets, monthly hour alternatives and the planning horizon. A monthly cap applies separately in each month. The workbook opens with $130,000, 84 hours and timely files. Changing the workbook leaves the source files unchanged.

## Results and definitions

- [All subsets](results/subsets.csv) lists 256 plans including the empty set. Each row gives grant count, cost, award, total hours and distinct priorities. The label none means no grants.
- [Feasible assignments](results/feasible.csv) lists each fully schedulable set once per budget, monthly limit and readiness condition. A1 means grant A starts in month 1. The m1, m2 and m3 fields are booked hours.
- [Decision table](results/decisions.csv) has one row per setting and policy. Eligible counts include the empty plan. Budget checks internal dollars only. Pooled adds the quarterly hour limit. Calendar requires an actual schedule. The initial plan is ranked by most priorities, highest award, lowest internal cost and alphabetical ID string. Missed counts the fewest starts lost after choosing that plan. Retained fields and the example schedule describe the largest feasible subset, using the same ranking for ties.
- [Stress results](results/stress.csv) fix each timely selection and vary late files. Each row allows a fresh schedule without substitution. A letter in late identifies a delayed proposal whether selected or not. Pattern counts carry no likelihoods.

[Reference code](run.py) uses deterministic enumeration. The [starter](starter.py) intentionally pauses for your solutions. The [workload study](https://pubmed.ncbi.nlm.nih.gov/29714592/) and [activation study](https://pubmed.ncbi.nlm.nih.gov/30222419/) motivate separate capacity and readiness checks. All numeric assumptions here were invented for teaching.
