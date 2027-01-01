# VC-05 • Is the fourth year worth funding?

Private fictional exercise • 1 January 2027 UTC • R1

**In the worked case, renewal adds $3,178.71 in discounted sponsor cash through final settlement. It still needs $2,000 of extra budget in year 4. The same payment terms can require $2,000 or $4,000 of opening cash depending on which transaction clears first.** The three figures answer different questions.

[Independent practice kit](Practice.zip) · [Seven stages](learn.md) · [Worked key](answers.md) · [Pre-run design](design.md) · [Source checks](sources.md) · [Earlier five-year exercise](../contract_cases/README.md)

## The choice

At the end of year 3, stop or pay $2,000 at the start of each of two more years. Both branches already incurred the same $20,000 launch cost and the first three fees. Assume 40 hypothetical avoided visits per active year, $100 fully converted to a receipt per unit, a one-year payment lag and 5% discount. For the first comparison, stopping produces no new credits beyond the claim already earned in year 3.

| Question | Calculation | Consequence |
|---|---|---|
| Does the five-year project recover its launch investment? | Renewal balance at inception, counting payments through year 5, is −$15,583.52. | Historical recovery fails. |
| What cash difference does renewal add from today? | Renewal minus stopping, valued at time 3, gives −$276.64 through year 5 and +$3,178.71 through year 6. | The final settlement changes the sign. No sixth year of activity occurs. |
| How much additional annual spending is needed? | Undiscounted net spending under renewal minus stopping is +$2,000, −$2,000 and −$4,000 for years 4–6. | A $1,000 annual ceiling fails. A $2,000 ceiling passes. |
| Can the account pay the next invoice? | The committed opening $2,000 covers the first fee. At time 4 the prior $4,000 claim and next $2,000 fee fall due. | If the account can use the old credit first, $2,000 suffices. Otherwise it needs $4,000 to open. |

The old claim belongs to the sponsor either way. It can change liquidity but contributes **zero incremental cash**. A provisional negative balance indicates a funding shortfall. No overdraft or automatic reinvestment authority is implied. The illustrative screen requires positive incremental discounted value, enough cash at each transaction and compliance with each annual spending limit.

## What if stopping preserves some of the effect?

If 17 units per year remain after stopping, renewal adds $168.23 through settlement. At 18 it loses $8.85. If 20 remain, receipts exactly offset the two fees in nominal dollars, yet delayed collections leave a discounted loss of $363.03. These are conditional comparisons. There is no evidence that any visits were prevented.

![At 40 hypothetical units with a one-year payment lag, the final-settlement value turns negative between 17 and 18 retained units. The year-five value stays negative.](results/renewal.svg)

At the other extreme, take 80 under both options, full conversion and no lag. The renewed project has **+$5,543.91** from launch through year 5. It still gives up **$3,904.76** at the renewal date relative to stopping because it adds costs and no additional activity. Neither launch recovery nor units avoided establish better health or access.

## Use the tables

* [240 comparisons](results/decisions.csv). The first six fields specify renewal units, conversion, lag, prior credit control, transaction order and retained units after stopping. Compare rows with `40,100,1,available,receipt_first,0` and `40,100,1,available,fee_first,0`. The $2,000 screen changes. Value and annual net budget remain equal. Numerator and denominator give the exact incremental discounted amount through time 6.
* [180 annual rows](results/budgets.csv). The fee belongs to the service year and is paid at its start. Credits are assigned to the year of collection. Positive differences require more funding. Account ownership does not change the sponsor’s budget.
* [240 transactions](results/transactions.csv). Each five-row path covers renewal only. It uses gross credits under that branch. The stop option is excluded from this cash account. A blank service year denotes no underlying activity for a zero credit. The parent column keeps retained cash visible.
* [96 boundary checks](results/bounds.csv). Each tests 81 whole residual counts. A maximum of −1 denotes no feasible count. Zero permits the no-residual case. A positive value beside a failed boundary can indicate a budget or liquidity failure.
* [216 historical controls](results/controls.csv). The independent calculation also matches 36 original pilot settings and 1,512 historical ledger rows. The new charts and comparisons use no prior results as model inputs.

## Verify offline

Run here with standard Python 3.10+. [Input hashes](inputs.sha256) and [freeze time](frozen.txt) precede the calculation. [Implementation](renewal.py) uses exact fractions and branches projected separately. [Eight tests](test_renewal.py) check a different closed-form calculation, annual limits, transaction priority, historical recovery, threshold ties, adverse cases and byte regeneration. [Check log](checks.txt). The initial ordering test exposed inconsistent labels for receipt and credit. Receipt-first behavior had relied on initial insertion order. The explicit priority and corrected test regenerate identical outputs.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B renewal.py
python3 -B curve.py
python3 -B practice.py
```

The last three commands regenerate this supplement’s CSVs, [plot](curve.py) and [practice kit](practice.py). This AI-assisted analysis is a finance exercise for a fictional sponsor. It supplies no care recommendation, economic evaluation of health effects or real budget authority. Human review should establish the comparator, actual timing, restricted funding, alternatives for staff capacity and access outcomes before considering any practical interpretation.
