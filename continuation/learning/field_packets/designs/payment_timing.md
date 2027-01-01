## Fictional accounting rules

Use inputs/months.csv in service month order 1 through 12. Check positive members, nonnegative visits and outside spending, and process percentages within zero through 100. Opening balance is 30,000 currency units. Work in integer cents. Round absolute amounts half up to a cent and then apply the sign.

Monthly service expense is 6,000 plus 75 per visit. Ordinary linked receipts earned are 14.56 per member if the process percentage is at least 90 and 13.44 otherwise. The alternative visit arrangement earns 140 per visit and has no settlement. The linked signed settlement is the specified share of the sum over service months of 10 per member minus scaled outside spending. Multiply the outside_dollars column by the scenario percentage divided by 100. Share applies to either sign unless separate downside and upside rules are given. Recognize the settlement at the end of service month 12. Scale ordinary collections independently and collect or pay the signed settlement in full.

## Monthly control ledgers

First use full collections and no volume change. Compare the visit arrangement at one-month ordinary lag to all linked combinations of ordinary lags 0, 1 or 3 months, symmetric shares 0%, 50% or 100% and outside scales 80%, 100% or 120%. Settle in month 13 plus the lag. Track earnings, expense, receipts, signed payments, pending amounts and closing balances through month 16.

As a second control use ordinary lags one for visit and three for linked. Cross common changes of −20, 0 or +20 visits per month with ordinary collection of 0%, 90% or 100%, settlement 4 or 12 months after year end, downside 0%, 50% or 100% and outside scale 100%, 120% or 200%. Share half of positive gains. Compare balances in month 16, the lowest monthly close and the final change through month 24 for both options.

## Dated test

Use twelve service months and twelve runoff months of exactly 30 days each. After month 12 generate no new services or expenses. Keep original volumes, collect ordinary payments fully and share signed amounts at 50%. The primary linked case has ordinary lag two months, outside scale 100% and settlement on month 16 day 28. Cross ordinary lags 1, 2 or 3 with outside scales 100% or 120%, settlement month 13, 16 or 24 and settlement day 5 or 28. Include a separate visit arrangement at lag one using only the two timing extremes.

Pay half the provider expense on day 10, rounded down in cents, and the rest on day 25 in each service month. Collect each ordinary invoice in its service month plus the lag. An invoice chosen for early processing arrives on day 5 of that due month. Otherwise it arrives on day 28. Each priority costs one processing slot independent of amount. Net all simultaneous events before scoring the day. Continue the ledger through negative balances without new cash, fees, interest or service interruption.

For each linked setting consider all subsets of the twelve invoice IDs, grouped by exact number k selected. For each alternative calculate the lowest end-of-day balance and its first date, first negative close if any, negative-day count, cumulative absolute deficits in currency-unit days and additional opening amount needed to avoid any negative close. Count negative days in months closing nonnegative. Track monthly minimum and number of negative month ends separately. Reconcile the closing amount on day 720 with opening plus total earned margin under full collection.

At each k minimize required extra opening amount then total deficit-days measured in currency-unit days. For the worst alternative reverse both criteria. Break remaining ties by earliest sorted invoice tuple in both rankings. Compare with the first k invoices by service month. Count subsets with no negative days and find the first k allowing that result if it exists. Retain extremes for each setting and save the full primary comparison with a daily witness. These are invented administrative rules for private practice. They provide no financial recommendation.
