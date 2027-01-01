# Does a higher margin cover the bills?

Use the [workbook](outputs/01a2b581-2f54-7b63-9dc3-7d74c9c7b6fa/VC-01.xlsx) on a local copy. Work in dollars, with fixed service volume. Keep each run on paper or in a separate record so you can compare it after changing the controls.

1. **Define the comparison.** On Summary, distinguish the margin earned in months 1–12 from cash on hand in month 12. Identify which column pays per visit and which pays per member. Write down the lag and the opening balance on Terms.
2. **Rebuild a month.** Use the first service row on Terms and the fixed rates in G8:G16. Calculate fixed plus variable cost, each earned amount and both margins. Find the month each payment first appears on Calendar rows 26–27. Explain why a visit can create margin before money arrives.
3. **Audit settlement.** Sum the twelve membership counts and multiply by the benchmark per member. Subtract scaled outside spending. Multiply the difference by the provider share. Check Calendar C46:C49. Locate the amount in the earning and cash rows and explain the two dates.
4. **Reconcile the year.** At month 12 check each plan separately. Opening cash plus cumulative margin must equal closing cash plus the signed amount pending. Repeat for month 16 using the same earned margin. Record the earliest month with the lowest cash balance.
5. **Test timing.** Change only Terms C8 from 3 to 1. Predict what should happen to the chart, then compare the month-12 amounts, the minimum and the month-16 balances. Restore 3. Explain why the annual settlement is still pending at year end even with a lag of zero.
6. **Test risk.** Change only C10 from 100 to 120, leaving share at 50. Calculate the settlement, annual margin, month-12 cash and final cash. Restore the initial inputs. Find the smallest nonnegative whole-dollar opening balance that would avoid a negative month-end balance for the linked contract at the starting terms.
7. **Defend the result.** In ninety seconds explain which contract has higher earned margin and which needs cash sooner. Identify one assumption that reverses each comparison. Explain what a full claims history and a signed contract could establish that these examples cannot.

Use [worked answers](answers.md) after writing your predictions. If Summary D20 reports an input problem, correct the flagged Terms row before interpreting the numbers.
