# VC-01 · Earned margin and the collection calendar

A fictional provider delivers the same 1,200 visits under two payment rules. One pays per visit. The other pays per member, adjusts for a process threshold and shares a difference in outside spending. Follow the dollars for 16 months to see when the payment with a higher annual margin leaves less cash at year end.

## Start with one month

Use the [seven-step guide](learn.md) with the [monthly input](months.csv). Try the first calculations by hand. Then choose the [spreadsheet with formulas](starter.csv) or [Python scaffold](starter.py) to build your own comparison. Use the [worked checks](answers.md) after saving your attempt. Repeat later using only the [independent brief](challenge.md) and monthly input.

The spreadsheet CSV includes 208 formulas. Import with comma separators, double quotes as text delimiters and English formula names. Enable formula evaluation for this inspected local template. Save a working copy in XLSX or ODS format before editing. In S2 through V2 enter the linked lag in months, risk share in whole percentage points, outside spending as a percentage of base and opening dollars. The defaults are 3, 50, 100 and 30000. Do not append percent symbols. Controls are independent of the reference Python runs.

## Reference run

In a terminal inside this folder, use standard Python 3.9 or newer.

```
python3 -B -m unittest discover -v
python3 -B run.py --output replay
```

The first command checks the [tests](test_payments.py) against the saved results. The second writes a fresh copy to replay. Running [run.py](run.py) without an output folder replaces the saved results.

## Read the tables

- [months.csv](months.csv) has one row per service month. Members are monthly covered counts. Visits are completed encounters. Process is an invented percentage. Outside dollars are paid by the counterparty and influence only the settlement.
- [Summary](results/summary.csv) has one visit comparator and 27 linked scenarios. The identifying fields are plan, lag, share percentage and outside percentage. Ordinary plus adjustment equals annual revenue. Margin is revenue less provider cost. Margin percentage uses revenue as its denominator. Low cash is the lowest month-end balance over months 1–16.
- [Ledger](results/cash.csv) has 448 rows. Each scenario has 16 months. Ordinary and adj_earned are recognized amounts. Ordinary_paid and adj_paid change cash. Net_earned subtracts current provider cost. Pending is cumulative earned revenue less signed payments. Closing is month-end cash. All amounts are fictional dollars.

Read the [decision memo](memo.md) and [G04 manuscript](G04.md). This AI-assisted educational model awaits human review. It provides no accounting, financial, contracting or clinical advice.
