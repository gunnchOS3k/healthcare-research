# G04 / VC-01 · Design fixed before enumeration

1 January 2027 UTC. Private exploratory calculation on fixed fictional inputs. I reviewed the earlier cash results, timing exercise, workbook, candidate dossier and venue rules before setting this design. This is a local analysis plan, with no timestamp authority or preregistration. The human policy gates are recorded in [evidence.md](evidence.md). No new observations, manuscript work or forecast of payment probabilities.

## Question and unit

Given these exact twelve known service amounts and costs, can a reader identify whether *any* of the sixteen monthly closes is negative if they know the exact lag histogram, the dollars in each lag bin, and selected cash snapshots? If not, what smallest fixed set of additional month ends would settle that binary question for every schedule? Retrospective identification only. Do not optimize a payment action or infer a daily balance.

Use the original VC-01 service-month table. Work in integer cents. Start with $30,000. Each month costs $6,000 plus $75 per visit. A single ordinary payment per service month equals $14 times membership times 1.04 at a process score at least 90, otherwise 0.96. Assign independently as possibilities, without probability, the original lags 0, 1 or 3 months to each ordinary payment. Bill in the service month. Collect fully in one transfer, allowing simultaneous receipts. Add half the difference between $10 per member-month and unscaled outside spending to earned revenue in month 12. Pay that signed settlement in month 16 for all schedules, after the ordinary receipts. No service costs after month 12. Continue arithmetic through deficits. No clawbacks, interest, opening receivables, truncation or rounding of disclosed amounts. A zero closing is adequate for this exercise. Never add outside spending to operating costs.

Enumerate the full 3^12 words of lag digits in service order. Repeat the grouping on the subset whose payment months never decrease with service month, ties allowed. This tests sensitivity to permitting later invoices to clear first. The comparison changes admissible histories only. The set is finite and complete under these choices.

## Nested disclosures

All readers know the foregoing rules, amounts, opening cash and settlement, but the individual lag assignments are hidden.

1. **counts** gives the numbers of ordinary batches in the three exact lag bins.
2. **amounts** adds the exact total cents attributed to each bin.
3. **year** adds the month-12 closing cash.
4. **quarters** adds the month-3, month-6 and month-9 closes. Together these four closes imply quarterly ordinary receipts given the fixed costs.

Rebuild collected amounts and closing balances by month. Group schedules with identical disclosed keys within each ordering rule. For each group take the smallest and largest possible minimum close, the range of month-12 cash, and whether both a negative and a nonnegative minimum occur. Bounds are attained extrema, with no interpolation or equal weighting. Tally groups and schedules separately. Report a bounds table by count vector. At each disclosure keep one pair demonstrating the widest spread across groups with both outcomes, using lexicographically smallest lag words at tied endpoints then the smallest pair among groups. If none straddle zero, take the widest spread and label it unambiguous. Also display both paths in monthly detail.

For each pair with opposite outcomes within a **quarters** group, record which of months 1, 2, 4, 5, 7, 8, 10, 11 differ in cash. Test all 256 fixed subsets of these eight dates. A subset is sufficient exactly when it intersects every difference set. Retain all smallest sufficient subsets and an example pair for each distinct difference set. If no opposite pair survives then zero more observations suffice. This test assumes exact snapshots. It concerns a preselected universal list, not an adaptive audit or a direct report of the minimum. The controls-first output should support a local teaching comparison.

## Verification and stopping

* Check all three homogeneous lag assignments against the frozen original summary and monthly rows at 50% share and 100% spending. Where the original settlement occurred earlier, align its payment to month 16 before comparing levels. Reconcile the fixed visit comparator, the saved workbook defaults and the prior all-three-month timing study's monthly minimum. Keep earlier within-month results separate.
* Use an independent recurrence for the range of minima at each count vector, with only the last two lags and counts as state. Verify certificate paths with a separate cumulative calculation. Check the strongest example by a direct filtered full scan or a combination-based search. Verify that adequate dates actually classify, that smaller selections fail, and that all tables reproduce from the stored inputs.
* Freeze the design and source hashes before enumeration. Stop after the finite tests. Record empty sets and ties. Never interpret a schedule count as a probability, a set of choices as actual collections, or the result as an estimate of required financing.
