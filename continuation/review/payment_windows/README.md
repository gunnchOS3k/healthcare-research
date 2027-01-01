# Payment windows · Three fictional finance decisions

Private teaching exercises, 1 January 2027. The [design](design.md) and [input fingerprints](freeze.sha256) precede this local run. The denial ledger, reminder budgets and network settlements represent separate simulated populations. All dollar amounts and timing rules are illustrative. These examples offer no advice about an actual claim, outreach program or contract.

## HF-03 · Denial aging and recovery waterfall

With three daily filings, a 30-day filing limit and seven days between approval and payment, prioritizing the largest amounts collected the most by each claim's own age 60. It also left 62 appeals unfiled when their deadlines expired and collected $15,930 less by final settlement than oldest-first filing. Protecting claims within two days of expiry left one expiration, a $446 claim carrying a simulated failure outcome. The scheduler never sees that outcome.

| Priority | Paid by own age 60 | Cash by calendar day 90 | Expired | Final receipts |
|---|---:|---:|---:|---:|
| Oldest | $86,637 | $65,608 | 0 | $143,650 |
| Highest value | $106,793 | $64,225 | 62 | $127,720 |
| Value with expiry protection | $102,764 | $64,374 | 1 | $143,650 |

Under expiry protection, eligibility has the largest unpaid age-60 amount. Of $87,293 denied in this category, $28,438 has been collected. The remaining $58,855 comprises $24,868 awaiting a decision, $10,415 approved but unpaid, $23,572 of final failures and zero expired dollars. The exercise distinguishes time still needed to collect from definitive losses. No actual recoverability, administrative burden or filing right is known.

[36 comparisons](results/HF-03.csv) use daily slots, priority, filing days and payment lag. The [category waterfall](results/waterfall.csv) retains all cases and [claim history](results/claims_example.csv) shows the three rules at the worked setting. Day zero means no filing, decision or receipt in the respective column. Foregone dollars count only expired claims with a preassigned success outcome. They are an after-the-fact diagnostic. The filing limit is inclusive.

## HF-04 · Budget impact and incremental expected attendance

At usual volume, high assumed response, $2,000 annual funding and no minimum phone coverage, the best modeled channel mix pays $1,988 for 64.1 extra expected visits. Text alone costs $974 for 33.4. The additional $1,014 buys an assumed 30.7 more, or $33.03 per additional expected attendance. Mixed plans are selected for greatest expected attendance under the constraints. Their average cost per gain need not be lowest.

| Funding | Minimum phone-only coverage | Gross cost | Extra expected visits | Cost per extra visit |
|---|---:|---:|---:|---:|
| Annual | 0 months | $1,988.00 | 64.1 | $31.01 |
| Quarterly | 0 months | $1,989.50 | 62.1 | $32.04 |
| Annual | 12 months | $1,991.00 | 61.0 | $32.64 |
| Quarterly | 12 months | Infeasible | — | — |

The first quarter would need at least $522 to call all phone-only bookings versus $500 available. A full-year total can conceal that shortfall. The [72 comparisons](results/HF-04.csv) use volume scale, response case, annual budget, funding schedule and minimum phone-only months. The [monthly ledger](results/monthly.csv) shows activation, attempts, cumulative expense, authority and gains for every feasible plan. The plan column is a twelve-character sequence. Preserve leading zeros when importing.

| Monthly code | Both-channel bookings | Phone-only bookings |
|---:|---|---|
| 0 | None | None |
| 1 | None | Call |
| 2 | Text | None |
| 3 | Text | Call |
| 4 | Call | None |
| 5 | Call | Call |

The [optimizer](outreach.py) keeps feasible partial plans by month, activated channels and phone coverage. With those three states equal, a cheaper plan with equal or better gain is always available to replace a costlier one. Ties prefer lower cost then the smaller code sequence. Undefined ratios are −1. Infeasible plans have blank outputs. The incremental columns compare with standalone text even when its separate feasibility flag is zero. In that case the comparator would violate a constraint. The optimization assumes exact future volume and responses. The unreachable group receives no outreach. Actual consent, access, staffing, effect and cost remain unknown.

## VC-02 · Provisional award and settlement threshold

The supplied network year has $90,000 of savings, 12,000 member-months and $40,000 coordination expense. At a $90,000 gate with 50% sharing of the whole amount, a **$1 upward spending revision** moves savings below the gate. The $45,000 preliminary award becomes zero. With no separate fee, margin falls from +$5,000 to −$40,000.

| Award withheld | Paid in December | December cash | Month-15 return after $1 revision | Final cash |
|---:|---:|---:|---:|---:|
| 0% | $45,000 | $25,000 | $45,000 | −$20,000 |
| 25% | $33,750 | $13,750 | $33,750 | −$20,000 |
| 100% | $0 | −$20,000 | $0 | −$20,000 |

Deferring payment reduces the amount returned and leaves less December cash. It cannot change the final entitlement. At a $50,000 gate and no fee, paying 50% of all savings requires $80,000 to break even. Paying 50% of only the excess requires $130,000. In the unrevised year this second structure produces a $20,000 award and a $20,000 loss.

[288 contract comparisons](results/VC-02.csv) use gate, whole or excess sharing, withholding percentage, fee per member-month and signed upward spending revision. The [monthly simulator output](results/settlement.csv) tracks outlays, receipts, signed settlement and closing cash. Revision headroom is original savings less savings needed. A negative number means savings already fall short. The signed ceiling is final entitlement plus fees. A negative ceiling offers no feasible nonnegative cost. Extra opening cash is the modeled amount needed to eliminate the worst interim deficit, including expenses paid before that month's receipts. No actual financing, quality adjustment, service response or contract interpretation is assumed.

## Independent checks and restart

[Ten tests](checks.txt) include an independent daily filing calculation, a second annual optimizer minimizing expenditure for each exact gain, exhaustive four-month enumeration, cumulative settlement arithmetic, exact gate boundaries and byte regeneration. Checked earlier records include [eight filing settings](results/HF-03-controls.csv) and 2,880 histories, [12 outreach settings](results/HF-04-controls.csv) and 72 monthly records, and [128 network settings](results/VC-02-controls.csv) and 1,920 cash records. Results are deterministic scenario counts. No human reconstruction or empirical validation is implied.

Start with [three separate seven-stage exercises](learn.md) and check [the worked key](answers.md) afterward. Run from this folder on Python 3.14.7 with the standard library. Last command optionally exports to a new folder.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B run.py fresh
```
