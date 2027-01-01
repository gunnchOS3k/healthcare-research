## Reading the new experiment
The interactive settings extend the earlier lesson. Check extensions/people/README.md for assumptions and units. The original rebuild assignment below remains separate.

# VC-01 · Learn to track earnings and cash separately

Use two 45-minute sessions for the workbook and a third for the Python replay. Bring a blank workbook, [months.csv](../../../projects/VC-01/months.csv) and a notebook. Copy each formula yourself before comparing the [formula template](../../../projects/VC-01/starter.csv). Save a prediction about the effect of a longer payment lag.

## 1 · Read the same service year twice

A visit is a completed service. A member-month is one covered person counted for one month. The same person can contribute in several months. Both arrangements pay for the same fictional activity.

Import months.csv into a fresh worksheet, preserving its headings in row 1. A through E should give month, members, visits, process score and outside spending. Process is stored as 88 for 88%. Leave those cells as ordinary numbers.

1. Confirm that A2:A13 runs from 1 to 12. Check for blanks and negative counts. Use `=SUM(B2:B13)` for covered member-months, `=SUM(C2:C13)` for visits and `=SUM(E2:E13)` for spending. Check that every score falls between 0 and 100.
2. Extend column A with 13, 14, 15 and 16. Add zeros in B through E on those rows. Prior payments can still arrive after services stop.
3. Put controls in S2 through V2. Enter 3 in S2 for the linked lag, 50 in T2 for percentage sharing, 100 in U2 for outside spending scale and 30000 in V2 for opening cash. Write these labels directly above each control. Store all four as ordinary numbers.

In the studio, set the linked payment lag to three months and examine the cash lines. Identify the first month with a negative closing balance. Now choose zero lag without changing the sharing percentage or spending. Which annual amount stays the same? Explain the result using your worksheet.

## 2 · Price one month before considering timing

Month one has 980 members, 90 visits and a process score of 88. On paper calculate the provider cost as 6,000 + 75 × 90. Price the visits at $140 each. For linked payment multiply 980 by $14, then apply a factor of 0.96 because 88 falls below 90. Compare each amount with cost.

Enter the following headings and formulas. Copy row 2 down through row 17. The dollar signs inside formulas keep control cells and full-year totals fixed when copied. For a local spreadsheet that uses a different formula separator, use its normal syntax.

| Cell | Meaning | Formula |
| --- | --- | --- |
| F2 | Provider cost | `=IF(A2<=12,6000+75*C2,0)` |
| G2 | Visit earned | `=140*C2` |
| H2 | Linked ordinary | `=ROUND(14*B2*IF(D2>=90,1.04,0.96),2)` |

Month three has a score of exactly 90. It earns the higher multiplier. Confirm that F14 is zero because month 13 has no operating expense.

## 3 · Compute the annual risk adjustment

Multiply the annual member-month count by $10. This is the benchmark. Multiply total outside spending by U2 divided by 100. Subtract that amount from the benchmark and multiply by T2 divided by 100. A negative value creates a future repayment. Outside costs never enter column F.

Enter the following in I2 and fill down. Only the month 12 row records this adjustment as earned.

```
=IF(A2=12,ROUND((10*SUM($B$2:$B$13)-SUM($E$2:$E$13)*$U$2/100)*$T$2/100,2),0)
```

Put `=G2-F2` in O2 for monthly visit margin and `=ROUND(H2+I2-F2,2)` in P2 for monthly linked margin. Fill through row 17. Add the first 12 values in each margin column. To obtain annual margin as a share of adjusted revenue, use `=SUM(P2:P13)/SUM(H2:I13)` for linked and `=SUM(O2:O13)/SUM(G2:G13)` for per visit. Format just those two ratios as percentages.

## 4 · Move earnings onto a payment calendar

For a three-month lag, month four receives month one's ordinary linked amount. The annual settlement needs one additional month for reconciliation after the service year, then the same lag. At lag three it changes cash in month 16.

| Cell | Meaning | Formula |
| --- | --- | --- |
| J2 | Visit receipt | `=SUMIF($A$2:$A$17,A2-1,$G$2:$G$17)` |
| K2 | Linked ordinary receipt | `=SUMIF($A$2:$A$17,A2-$S$2,$H$2:$H$17)` |
| L2 | Signed settlement | `=IF(A2=13+$S$2,$I$13,0)` |
| M2 | Visit cash | `=ROUND($V$2+SUM($J$2:J2)-SUM($F$2:F2),2)` |
| N2 | Linked cash | `=ROUND($V$2+SUM($K$2:L2)-SUM($F$2:F2),2)` |
| Q2 | Visit pending | `=SUM($G$2:G2)-SUM($J$2:J2)` |
| R2 | Linked pending | `=ROUND(SUM($H$2:I2)-SUM($K$2:L2),2)` |

Fill through row 17. SUMIF searches the month column for the service month that generated a payment. It returns zero if no month matches. In each cash formula the opening row stays fixed while the last row advances. The range from K through L includes both types of linked receipt.

## 5 · Reconcile, graph and test

1. In W2 enter `=ROUND(N2+R2-$V$2-SUM($P$2:P2),2)`. Fill down. Every value should be zero. Repeat in X using M, Q and O for visit payment. Both pending amounts should end at zero.
2. Use `=MIN(N2:N17)` for the lowest linked closing balance and `=MATCH(MIN(N2:N17),N2:N17,0)` for the first month when it occurs. Opening cash is excluded. Graph A against M and N as two lines. Add a horizontal zero line. Mark the lowest month and month 12.
3. Create a two-column chart for the annual percentages from step 3, keeping the axis crossing at zero. Change U2 to 120. Describe which chart first shows the settlement's effect. Restore U2 to 100 and change S2 to 1. Explain which annual amounts remain unchanged.
4. Compare your workbook with [starter.csv](../../../projects/VC-01/starter.csv). When importing the inspected template, use commas, double-quote text delimiters and English formulas. If offered options, enable formula evaluation and keep quoted fields eligible for formula parsing. Verify that F2 shows a number. Save the editable copy in XLSX or ODS to retain formulas and chart.

## 6 · Rebuild the calendar in Python

Place [starter.py](../../../projects/VC-01/starter.py) in your input folder. Run `python3 -B starter.py` from that folder. Complete each function and run it again.

1. Use whole cents. In service, multiply visits by 14,000 for visit revenue. Linked revenue in cents is 14 times membership times either 104 or 96. Costs in cents are 600,000 plus 7,500 per visit.
2. In settlement, benchmark cents are 1,000 times annual member-months. Scaled outside cents equal the input dollar total times the whole-number scale. Multiply their signed difference by the share and divide by 100. All grid results are exact whole cents. Return zero under per-visit payment.
3. In replay use positions 1 through 16 of a list for cash dates. Add each month's ordinary amount to position month plus lag. Recognize the adjustment in month 12 and place its cash effect in position 13 plus lag. Subtract expenses only in service months. Track cumulative earned revenue and receipts separately to obtain pending amounts.
4. Record every monthly row. Compare cash plus pending against opening plus cumulative earned margin in cents. Identify the first minimum with `min(ledger,key=lambda row:row["closing"])` if you used the field closing.
5. In compare run the visit case once at lag 1. Nest linked loops over lags 0, 1, 3, shares 0, 50, 100 and outside scales 80, 100, 120. Export one annual row and 16 monthly rows per case with csv.DictWriter. Convert cents to dollars only for output. Your two files should contain 28 and 448 data rows.

## 7 · Defend a comparison and start over

Show a classmate two scenarios with the same annual linked margin and different cash at month 12. Then find two with the same month 12 cash and different margins. Explain which payment moves in each comparison and why.

Save your workbook, charts, code, prediction and interpretation. Compare with the [worked checks](../../../projects/VC-01/answers.md) and [reference run](../../../projects/VC-01/run.py). The next day attempt the [independent assignment](../../../projects/VC-01/challenge.md) with only the input CSV and the brief. Its new combination is outside the published grid.

## First practice session · read a comparison
Open Experiment. Select setting = visits +0 pay 100% lag 4 downside 50% outside 100%. Choose Keep for comparison. Find linked low usd. Write down the reading and what one row represents.
Select setting = visits +0 pay 100% lag 4 downside 50% outside 200%. Read the labels as printed, keeping any numeric codes as text. Both cases use no extra visits, 100% collection, four-month settlement lag and 50% downside. The reading represents lowest linked balance in USD.

1. Identify the change in outside spending multiplier. Give both values and the units or categories. Which features stay fixed?
2. What happened to linked_low_usd? Subtract the first reading from the second. Keep the sign and units. Use the CSV to avoid display rounding.
3. Price bridge funding at the lowest cash month. Which small practice could absorb the same lag without delaying payroll?

## If you get stuck
Use All settings to check lines 2 and 4, with the header as line 1. An empty field, a failed case and a measured zero have different meanings. After Reset, select the first case again. For a disagreement check the row, then the units, then whether you compared in reverse. When you can explain the result, close the table.

## Make your own case
For the independent stage, unpack Practice ZIP in an empty folder. Read challenge.md and inspect months.csv. Record the unit of each input and an example by hand. Rebuild the assignment there. The original input exercise and its supplemental stress test can answer different questions. Keep your first attempt. Invent a third case, state a decision rule before computing it and give one condition under which you would change your advice.
