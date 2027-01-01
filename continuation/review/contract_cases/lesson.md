# Contract cases · Independent practice

Start one track at a time. Use the supplied fictional CSV files and [rules](design.md) only. Keep each first attempt and its correction on separate pages. Save a short decision, the strongest counterexample and a question you cannot answer with the available data. Check your work only after completing all seven stages.

## 46 · VC-03 · Review calendar

1. **Explore.** Sketch the path from Monday intake to a complete file. Predict which of owner, attachment and contact should be captured earlier. Would your answer change if Friday's remaining queue waited until Monday?
2. **Explain.** Read [requests](../../contracts/VC-03/inputs/requests.csv) and [repair times](../../contracts/VC-03/inputs/repairs.csv). A zero means missing. List the files initially complete. Distinguish a due date, a readiness date, a check, a round and a file closure. Predict A08 repeat checks and rounds if every missing field starts on day 2 and gets checked daily with 100 slots on every day.
3. **Trace.** Make a page for serial repairs with one day between checks, three slots per weekday and no intake change. Start with a day 2 review. For each open day list the first three eligible fields in due-day, case and field order. Write whether each closes and, if needed, its next due date. Trace A05 through its last check.
4. **Guided rebuild.** Repeat after marking contact present at intake in every case. Tabulate closure by case, sum elapsed case-days by channel and compare A05. Determine which question the latest closure answers that a sum cannot.
5. **Rebuild independently.** Start again on a blank sheet. Repeat all four intake choices across both repair modes, three intervals, three slot counts and two calendars in the design. Keep one row per check and one row per file. Choose a field under each schedule. Contrast serial daily rechecks with three weekday slots and with 100 slots every day.
6. **Test.** Try a file with no missing fields and a field started day 2 with a two-day repair and two-day checking interval. Use an empty queue. Then explain why fewer repeat checks in a congested queue can be misleading.
7. **Defend.** In one minute, defend a proposed intake check and explain a case that waits longer. Identify new evidence needed to evaluate applicant burden and channel access.

## 47 · VC-04 · Who bears the next dollar?

1. **Explore.** Draw a provider and insurer column for a large annual excess. Predict whether a fixed annual credit changes who pays one extra dollar.
2. **Explain.** Read [losses](../../contracts/VC-04/inputs/losses.csv) and [boundaries](../../contracts/VC-04/inputs/terms.csv). Each loss stands alone. Draw the first $90,000, the next $60,000 and everything above. The provider pays the whole first band and 20% of each higher band. Write both uncapped allocations for L19 and L20.
3. **Trace.** Apply a $75,000 limit to the insurer's original contribution. Assign any excess to the provider. Transfer $5,000 from insurer to provider after the limit. Preserve both gross and net amounts. Repeat for L01 as a direction check.
4. **Guided rebuild.** Use all 20 examples. Rank provider net burdens, using the 18th smallest as the sample 90th percentile. Compare the unlimited contract, capped without credit and capped with credit. Calculate the total credit required to restore the original mean and the total credit required to protect every example.
5. **Rebuild independently.** From blank columns, extend to all lower bounds, provider shares, limits and credit combinations in the rules. Check both parties sum to each annual excess. Plot ordered provider burdens for the three zero-credit terms in the design. Count the capped terms with a mean no higher than the unlimited baseline but at least one higher individual burden.
6. **Test.** Keep the original 20% shares and $75,000 limit. Find the exact loss where the limit first binds, the shift there and the payer of the following dollar. Then set the tail share to zero and remove the limit. Compare the next dollar at $149,999 and at $150,000.
7. **Defend.** A committee member says the average reduction proves every annual loss is safer. Use one row to respond. Explain why these examples cannot establish a fair price.

## 48 · VC-05 · Receipt timing

1. **Explore.** Sketch times 0 through 6. Mark a five-year cutoff. Predict which profile could lose one receipt when payment is delayed by a year.
2. **Explain.** Read [assumptions](../../contracts/VC-05/inputs/assumptions.csv) and [profiles](../../contracts/VC-05/inputs/profiles.csv). A one means active. Explain the distinction between an annual count and a total count. For three active years, start with no discount, no operating expense, full conversion and no lag. Find the smallest annual count that covers the outlay.
3. **Trace.** For a full profile, 5% discount, full conversion and $2,000 per active year, write every expense at its payment time. Place each $100 annual unit receipt at the end of its year, then shift only receipts one year later. Discount each term by dividing by 1.05 raised to its payment time.
4. **Guided rebuild.** Sum expenses in present dollars. Divide by receipts through year five per annual unit and round up to the next whole count if needed. Test that count and one fewer for each lag. Compare both thresholds with the annual limit. Recalculate including the year-six receipt.
5. **Rebuild independently.** Use a new page for all four profiles and cross each with the discount, conversion, expense and timing choices in the rules. Treat zero receipts as a separate case. Draw the three lines for annual counts zero through 80 in the design. Compare crossings with exact whole-count thresholds.
6. **Test.** At zero discount, full conversion, no operating expense and one-year lag, compare short versus delayed activity. How can the same active count be feasible in one and infeasible in the other? Check zero conversion as well.
7. **Defend.** Explain to a committee why a positive all-receipts balance can coexist with a five-year shortfall. Identify the evidence needed to distinguish prevention from reduced access and a financial transfer from savings.
