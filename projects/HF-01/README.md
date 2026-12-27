# HF-01 · Operating and capital budget modeling

**Would a digital bed board pay for itself?** You are advising the finance committee of a fictional academic medical center. The highest five-year return belongs to a plan the committee cannot afford. Decide whether a subscription is worth taking to the next stage.

**Start without code.** Open [the standalone calculator](calculator.html). Change the capital limit to $90,000, then reduce conversion to 35%. Explain both changes in the recommendation before reading [the committee memo](memo.md).

| For this task | Open |
| --- | --- |
| Check a dollar amount or assumption | [Reference inputs](inputs.json) and [annual cash flows](results/budget.csv) |
| Compare all seven scenarios | [Decision table](results/decisions.csv) |
| Rebuild the case and practice an interview | [Exercises](practice.md) |
| Examine the research question and evidence gaps | [A05 protocol](A05.md) |

This AI-assisted teaching case contains invented prices, workloads and effects. It uses no patient or staff records. No learner contribution, authorship, clinical effect or real purchasing recommendation is implied.

## Reproduce the reference

Run from this directory with Python 3.9 or later. No packages, accounts or network access are required.

```sh
python3 -B -m unittest discover -v
python3 run.py
```

The tests compare a fresh run to both supplied CSVs. The second command rewrites them. Expect **21 option comparisons** and **126 annual rows** including year zero. For a separate experiment, copy `inputs.json` outside the repository, edit the copy, then use `python3 run.py --inputs /path/to/case.json --output /path/to/results`. The standalone calculator keeps its built-in reference assumptions when you run Python.

## Follow the money

The baseline is manual coordination. Every dollar is a change from that baseline in constant USD. A digital bed board displays availability and replaces some calls. Both contracts assume the same uptake and minutes released.

| Input in the base case | Meaning |
| --- | --- |
| 18,000 tasks × 6 minutes | Annual opportunity of 1,800 staff hours before adoption |
| 50% in year 1 and 80% thereafter | Fraction of tasks moved to the board |
| 55% conversion | Fraction of released hours that could replace paid overtime |
| 1,000 hours at $50 each | Ceiling and unit cash cost of avoidable overtime per year |
| $70,000 capital and $35,000 annual operating allowance | Independent gross spending limits, before savings |
| 5% real discount rate | Teaching assumption for translating future dollars into today's dollars |

For each year, multiply the hours released by the conversion fraction and cap the result at the available overtime hours. Multiply by $50. Subtract the recurring fee and any first-year training to get annual net cash flow. Deduct the equipment cost once at year zero. Five-year net present value (NPV) sums each year's net cash flow divided by `1.05` raised to that year.

The committee rules out plans over either budget and selects the remaining plan with the highest NPV to the cent. Exact ties favor manual, then subscription, then purchase. A negative `capital_room_usd` or `operating_room_usd` is a shortfall. The latter uses the most expensive year. `break_even_pct` is the smallest conversion percentage yielding nonnegative NPV, found by halving the search interval 50 times. It ignores affordability. A blank denotes manual and `unreachable` means even full conversion fails. Calculations use unrounded flows, so adding displayed cents can differ slightly from the reported total.

Each entry in `overrides` changes only the listed base fields. Enter decimal fractions between 0 and 1 for uptake, conversion and discount rates. Use nonnegative amounts for all other fields. The model holds prices and workloads fixed for five years and omits financing, taxes, residual value, service disruption and clinical outcomes.
