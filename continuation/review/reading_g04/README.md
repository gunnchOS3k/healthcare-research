# G04 • When does returning an advance mean taking a loss?

Private audit • 1 January 2027 UTC • fictional finance exercises only

[Reading and primary-source arithmetic](sources.md) · [AI and authorship rules](routes.md) · [Local plan](design.md) · [Verification](verification.txt)

**Holding back an award changes December cash and the amount returned later, yet leaves the lowest balance unchanged in all 96 matched network comparisons.** The earlier expense already came due. A large repayment can include money the recipient held temporarily. The same payment must not be deducted a second time as a new loss.

## Separate the two components

Read [VC-02 contract results](../payment_windows/results/VC-02.csv) lines 9 and 41, counting the header as line 1. Both use the whole-savings rule, $50,000 gate, zero fee and $120,000 revision. This changes $90,000 savings to −$30,000. The 25% downside charge is $7,500.

| Withholding | Advance paid | December close | Month 15 return | Amount reversing advance | Actual downside in the exercise | Final cash |
|---|---:|---:|---:|---:|---:|---:|
| 0% | $45,000 | $25,000 | $52,500 | $45,000 | $7,500 | −$27,500 |
| 100% | $0 | −$20,000 | $7,500 | $0 | $7,500 | −$27,500 |

Let P be paid provisional money and E be final signed entitlement. Month 15 transfers E − P. The amount returned equals max(P − max(E, 0), 0) for reversal **plus** max(−E, 0) for downside. Of 288 retained terms, 86 require a return. Fifty reverse a prior payment only, 24 represent downside alone and 12 include both. The latter 12 already contain the downside amount. Returns differ across withholding in 36 of the 96 trios, each fixed on all other controls.

## Prove the minimum

1. The [network inputs](../../revenue/VC-02/inputs/network.csv) have 12,000 member-months including 10,029 through October. Fee f is $0 or $1 per member-month, paid one month later. In [the ledger](../payment_windows/results/settlement.csv) each month's expense is paid first. Because every monthly expense exceeds the prior month's nonnegative fee and no award arrives before December, these expense-first balances decrease through month 12.
2. Immediately after December's expense, only fees for service months 1–10 have arrived. Balance B = $20,000 − $40,000 + 10,029f. This gives −$20,000 or −$9,971. December receipts add 981f plus P. Month 13 adds 990f. Neither can lower B.
3. After month 15 settlement, balance F = −$20,000 + 12,000f + E. The minimum is exactly min(B, F). Withholding cancels from both. Month 15 is strictly worse only if E < −1,971f. This happens for 36 retained settings. The result depends on the order of charges, nonnegative prior awards and absence of further expenses. A month-end-only ledger omits B.
4. In 48 trios December closing cash ranges from negative to nonnegative. Of these, 40 reach a strictly positive close and eight just reach zero. Every setting dips below zero at some point. Annual margin is positive in 42, zero in three and negative in 243. These dependent settings carry no population probabilities. No actual default, borrowing or behavior is modeled.

## Trace the original without combining populations

* In the [VC-01 monthly ledger](../../../projects/VC-01/results/cash.csv), six rows across three terms have a positive pending balance while a negative settlement is outstanding. Line 397 has $41,025.60 uncollected ordinary receipts and −$8,400 settlement pending. Net is $32,625.60. Lines 398–401 keep the same $8,400 obligation until payment. At month 15, pending is −$8,400. Paying it once yields $28,731.20 from $37,131.20. The outside expenditure already affects settlement. It is not another provider expense.
* **Two lag fields have different meanings.** In that file, ordinary lag 3 puts the adjustment in month 13 + 3. In the [stress comparison](../../extensions/people/results/VC-01.csv), ordinary lag remains 3 and the label varies the final adjustment month, 12 + 4 or 12 + 12. Lines 4 and 13 fix full collection, base visits, half downside and doubled outside spending. Month 16 shows −$16,868.80 versus +$37,131.20. The $54,000 difference is exactly the repayment still due. Both end at −$16,868.80 and have net −$46,868.80.
* Across all 81 matched pairs, later settlement raises month-16 cash in 36, lowers it in 27 and leaves it unchanged in 18. Thirteen change from negative to positive. Eventual total and reported lowest monthly cash are unchanged for each pair. No expenses or ordinary receipts follow month 15. For the full-year comparison ordinary payment loss is determined by the collection fraction, separate from the delay of the signed transfer.
* Preserve the earlier [quarterly counterexample](../claims_delay/results/paths.csv), lines 98–129. The two histories differ at months 2 and 5 alone, retain all four quarter closes, end at $40,131.20 and have minima of −$9,164.40 and +$4,710.60. Both pay the same $3,000 settlement. Here ordinary collection dates drive the discrepancy. [Daily timing](../payment_timing/README.md) instead changes the date within a month. Neither study can be used to add a second deficit to the network's pre-receipt balance.

[VC-04](../contract_cases/README.md) allocates annual excess losses, [HF-03](../payment_windows/README.md) tracks denials on separate clocks, and VC-03 tests intake completeness. They lack common payment or claim keys with the VC-01 service year. Even the shared count of 12,000 member-months in VC-01 and VC-02 cannot link the months, populations or opening funds. No cash or implied savings are combined.

## Verification and holds

[Audit](audit_g04.py) reads existing ledgers. [Independent tests](test_reading_g04.py) check unpaid amounts from future flows, reconstruct expense-first balances backward from final cash, classify returns by amount relative to advance and check the published CMS rounding. The Appendix I subgroup check followed the first calculation and is marked exploratory. [Input identities](inputs.sha256) and [time record](frozen.txt) document versions and sequence only.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B audit_g04.py
python3 -B -m unittest discover -v
shasum -a 256 -c audit.sha256
~~~

**Human review remains open.** Verify the direction, vintage and matched population of every real transfer, risks and measurement of service response, costs after close, adjustment rules and actual payment dates. Establish eligibility and original input provenance, prior circulation and individual contributions before considering any publication route. No data generated, no manuscript work, no real payment advice.
