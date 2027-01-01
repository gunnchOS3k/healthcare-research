# What changes when a deadline or contract limit binds?

[Input-only practice kit](Practice.zip) · [Practice steps](lesson.md) · [Worked solutions](answers.md) · [Design](design.md) · [Original pilots](../../contracts/README.md)

These private, AI-assisted exercises use three separate fictional populations. Keep their files, time scales and assumptions separate. Each decision table begins with five controls. Match all five to reach the underlying records. Counts of settings describe this grid only.

## 46 · VC-03 · Where should intake catch missing details?

[Process map](workflow.md) · [144 decisions](results/VC-03.csv) · [1,440 case records](results/delay_audit.csv) · [2,048 repeat checks](results/field_checks.csv)

Compare serial repairs, daily rechecks and three slots each weekday. With the sample received Monday, beginning with complete contact details saves the most elapsed time. Both channels improve in total. One paper file waits **three extra days**. The [process map](workflow.md) traces why.

| Field captured at intake | Total case-days | Paper | Portal | Repeat checks | Last closure day |
|---|---:|---:|---:|---:|---:|
| No change | 79 | 46 | 33 | 21 | 14 |
| Owner | 68 | 44 | 24 | 19 | 14 |
| Attachment | 60 | 39 | 21 | 13 | 13 |
| Contact | 53 | 27 | 26 | 15 | 11 |

At 100 daily slots with seven open days, attachment wins by one case-day over contact under the same serial repair rule. Across 36 combinations of repair mode, interval, slots and open days, contact wins 27, attachment seven and owner two. The preferred flag selects the best single change under the time objective in the design. The zero-change row supplies the matched comparison. No upstream effort, applicant burden, authorization outcome or cost is measured. Preserve both intake channels in any classroom redesign.

## 47 · VC-04 · Can a credit offset a lower insurer limit?

[240 term comparisons](results/VC-04.csv) · [4,800 allocations](results/loss_ledger.csv) · [Ordered burdens](results/risk.svg)

Hold the lower boundary at $90,000 and both higher provider shares at 20%. Gross insurer contributions stop at the stated limit. The fixed annual credit moves from insurer to provider separately. Compare each row to the unlimited, zero-credit split of the same 20 annual losses.

| Insurer limit | Credit | Provider mean | Provider rank 18 of 20 | Provider maximum | Insurer mean | Provider worse |
|---|---:|---:|---:|---:|---:|---:|
| Unlimited | $0 | $81,190 | $104,000 | $122,000 | $23,760 | 0 |
| $75,000 | $0 | $83,890 | $104,000 | $175,000 | $21,060 | 2 |
| $75,000 | $5,000 | $78,890 | $99,000 | $170,000 | $26,060 | 1 |

A $2,700 credit restores the original provider mean for this capped comparison. A $53,000 credit would be necessary to avoid worsening any individual annual example. Those amounts are total credits, before deducting any credit already offered. Across 216 capped terms, 99 preserve or lower the mean provider burden while increasing it in at least one example.

![The largest provider burdens separate despite matching rank 18 at zero credit](results/risk.svg)

Gross and net amounts are USD. A credit can put the provider below zero when excess loss is small. A cap hit includes equality. Shifted loss counts only the excess over the cap. The next-dollar percentages cover exactly one further dollar, before rounding any displayed summaries. The 18th value sorted low to high is the nearest-rank sample 90th percentile. No frequency model, premium, behavior change, enforceable terms or annual cash calendar is available.

## 48 · VC-05 · When does a receipt arrive too late?

[216 decisions](results/VC-05.csv) · [Annual discounted ledger](results/discounted_ledger.csv) · [Whole-count checks](results/threshold_checks.csv) · [Break-even curve](results/break_even.svg)

With five active years, 5% discount, $2,000 beginning-of-year expense and full conversion, moving each receipt back one year takes the five-year threshold from **68 to 87** hypothetical visits avoided per active year. At 80 annually, the five-year balance changes from +$5,543.91 to −$2,075.14. Including the later $5,969.72 in present dollars from year six lowers the delayed threshold to 71. It does not move the receipt into year five. Only 24 of 216 settings recover costs within five years at capacity. Another five reach coverage only after including year six.

![Five-year net dollars under three collections and expense assumptions](results/break_even.svg)

The chart uses $0 and $1,000 annual costs to keep the three crossings visible. The $2,000 stress above is in the decision table. The ledger lists years 0–6. Expense occurs at time zero and each active year's start. Receipts occur at the active year's end plus the lag. The receipt per annual count is a present value across all qualifying years for an additional one in **each** active year. A threshold above 80 is finite but infeasible under the assumed limit. A value of −1 signals no finite threshold. Calculations use exact fractions before display rounding. There is no observed prevention effect, link to actual savings or access assessment.

## Offline verification

Run here with Python 3.9 or newer. Choose an unused output directory. The test suite rebuilds in a temporary directory and compares every output byte. It also rescans due checks by day, reconstructs the provider side of every split and works backward through the cash ledger.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

For a fresh attempt, extract [Practice.zip](Practice.zip) in a separate folder and open lesson.md there. It contains six source tables and the two teaching notes only. [The kit builder](practice.py) runs separately from the analysis.

The [design timestamp](frozen.txt) and [input list](inputs.sha256) record the local freeze following review of the original pilots. All [seven control tables](results/controls.csv) matched across 1,484 records. [Saved checks](checks.txt) cover the local implementation. A changed input or control discrepancy stops the run. Keep the original frozen materials and assess any differences in a new version.

For VC-03 and VC-04, [G04](../dossiers/G04.md) remains open for a common encounter ledger, utilization and settlement assumptions and independent source review. VC-05 remains a separate portfolio exercise. Human review of scope, plausible inputs and decision objectives, independent reconstruction and oral defense remain open. These scenarios supply no medical, contractual or financial guidance.
