# VC-01 · Build two payment calendars from a blank file

Use only this brief and months.csv. Create a fresh workbook or program. Write down whether you expect the arrangement with the larger earned margin to have more cash at month 12. All assumptions are fictional.

## Activity and financial terms

The file gives service month, membership that month, completed visits, an invented process score in whole percent and outside spending in dollars. Check for exactly the months 1 through 12, positive membership, nonnegative visits and spending, and scores between 0 and 100. Every payment scenario uses the same rows. Each member present for one month contributes one member-month.

- Charge and pay provider costs of $6,000 each service month plus $75 per completed visit in that same month. Outside spending is paid by a counterparty. Exclude it from provider operating expense.
- Under per-visit payment earn $140 for each visit and receive payment one month later. No process adjustment or settlement applies.
- Under linked payment earn $14 per member-month. Multiply that month's amount by 1.04 when process is at least 90, otherwise by 0.96. Ordinary receipts arrive after 0, 1 or 3 months.
- At month 12 recognize a signed annual adjustment under linked payment. Calculate $10 times total member-months minus scaled annual outside spending, then multiply the difference by the risk share. Use 80%, 100% and 120% of input outside spending and 0%, 50% and 100% shares. Test every combination with every lag. Pay or collect the signed amount in month 13 plus the chosen lag. A negative amount reduces cash.
- Begin with $30,000 cash and no pending payments. Permit negative modeled balances. Months 13 through 16 have no new services, expenses or ordinary earnings. Continue recording cash movements. Ignore interest, financing, defaults and any future activity. Work to whole cents and round fractional cents away from zero at a half.

## Required output

Create a month-by-month ledger recording ordinary earnings, earned settlement, provider expense, ordinary receipts, signed settlement payments, net earned amount, pending amount and cash. Cash is prior cash plus all signed receipts less current expense. Pending is cumulative earned revenue minus cumulative signed receipts. Track each component even when the total pending amount is negative.

For each arrangement report total ordinary revenue, settlement, adjusted earned revenue, expense, margin dollars, margin as a percentage of adjusted revenue, month 12 cash and pending amount, the minimum closing cash over months 1–16 and its earliest month, and final cash. Plot annual margin percentages with a visible zero line. Show how the cash ranking can differ from the margin ranking. Test that at every month cash plus pending equals opening cash plus cumulative margin, and that all pending amounts clear by the end. Aim for agreement within one cent and 0.01 percentage points.

## New assignment

Add a linked arrangement with a two-month lag, 25% sharing and 110% of outside spending. Predict whether cash falls below zero before calculating. At what month does the settlement move cash? Compare month 12 cash, annual margin and lowest cash with the per-visit arrangement. Then derive the outside spending amount that would make this new arrangement tie the per-visit margin while keeping all other terms fixed.

## Independent submission

Keep the input, dated predictions, working formulas or script, tables, chart, verification log and a 150-word interpretation. Explain why the study cannot estimate changes in utilization or recommend a real contract. Record any assistance before opening a reference solution.
