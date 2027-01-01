# A05 • What can the payroll total establish?

Private research notes • 1 January 2027 UTC • [Literature, novelty and route review](evidence.md) • [Design](design.md) • [Checks](verification.txt)

**The selected option survived the main payroll test. The timing of payback sometimes did not.** Two independent experiments use earlier fictional inputs. All amounts are illustrative USD. Neither experiment measures actual payroll or supports a purchase.

## HF-01 • Compare both offers against the same clock

At one-hour payroll blocks and aligned roles, purchase leads subscription by **$343.72 to $12,248.49** over five years. Treating the two offers as if they faced unrelated underlying work would permit a much wider interval, −$53,774.73 to +$54,462.18. Its negative endpoint pairs incompatible assumptions about the hours already worked.

Use [blocks.csv](results/blocks.csv) with controls `block_minutes`, `subscribe_pattern`, `purchase_pattern`. Both offers meet $90,000 capital and $35,000 gross annual limits. The [prior calendar](../realization/design.md) assigns more released minutes to the role with overtime under alignment. Crossing gives more to the other role. Set both to aligned and change only block size.

| Block | Purchase less subscription, minimum to maximum | Same winner for every allowed underlying clock? |
| --- | ---: | --- |
| 30 minutes | $343.72 to $6,296.11 | Purchase |
| 60 minutes | $343.72 to $12,248.49 | Purchase |
| 120 minutes | −$11,561.04 to $12,248.49 | No. Both values can fall below manual. |

Across 16 combinations, 11 have a universal winner. **With both roles crossed and one-hour blocks, purchase always beats subscription but can lose to manual.** Holding paid time at 240 minutes per shift, switching worked time from 240 to 186 minutes moves purchase from −$42,017.94 to +$12,100.51 and changes the choice from manual to purchase. The column `max_gap_choice` uses the largest admissible gap everywhere. The endpoint choices in the next-to-last columns optimize only the difference between offers, so they can both be manual even when another clock favors purchase.

**Check one cell.** In shift one, year one, both aligned, subscription releases 132 minutes and purchase 78 for the paid role. With 240 worked, residuals of 108 and 162 round up to 120 and 180 payable minutes. With 198 worked, initial pay is still 240. Residuals of 66 and 120 now both cost 120. See [each attaining clock](results/witness.csv). Entries repeat 25 times per year and apply throughout the listed years. Time fields are minutes. Witnesses give one solution among possible ties.

The [prior cancellation model](../realization/README.md) requires complete removable blocks. Here the payroll charge rounds up each shift's remaining overtime. A smaller change can cross a payment threshold. Zero unused time reproduces every prior exact-role control at these limits. Every interval endpoint uses a common initial clock for both bids within each cell. Choices across cells can vary freely. Because cash differences add and all discount weights are positive, choosing each cell's extremum attains the global endpoint. Actual notice, staffing, claims, skill substitution, minimum guarantees or links between shifts could invalidate these assumptions. The bounds apply only to this mechanism.

## HF-02 • Can the balance go negative again?

[Timing table](results/timing.csv) controls are `uptake`, `months`, `downtime`, `conversion`, `overtime_h`, `loss_year`. The first two indicators of recovery are `first` and `sustained`. A loss year of 0 means no interruption. The [three-year terms](../../../finance/HF-02/terms.json) are separate from the purchase comparison.

At 80% uptake, 12 months lost, no background downtime, 55% conversion and a 1,000-hour annual pool, every timing releases 2,880 hours and avoids 1,584 paid hours in total. Each full year saves 1,800 × 0.8 × 0.55 × $50 = $39,600 before costs. Capital is due at inception. Training and the license still cost $18,000 in year one, then $14,000 in each later year.

| Year lost | End of year 1 | End of year 2 | End of year 3 | First / sustained recovery |
| ---: | ---: | ---: | ---: | ---: |
| 1 | −$35,142.86 | −$11,922.90 | $10,191.34 | 3 / 3 |
| 2 | $2,571.43 | −$10,126.98 | $11,987.26 | 1 / 3 |
| 3 | $2,571.43 | $25,791.38 | $13,697.66 | 1 / 1 |

Moving the unavailable year from first to second makes first payback appear two years earlier. Recovery that lasts to the end of the horizon is unchanged. The $2,571.43 initial surplus equals −$18,000 + ($39,600 − $18,000) / 1.05. The second year subtracts $14,000 / 1.05². These are discounted cumulative balances, separate from cash available to pay a bill.

All 144 original controls matched. Of 192 additional paths, five have a temporary first recovery. Each loses the full second year. **None changes the final invest or retain decision** compared with its original first-year timing. These counts describe the enumerated scenarios. No likelihood, contract enforcement or post-horizon performance follows.

## Repeat privately

Use the standard library from this directory. The [freeze](freeze.sha256) precedes the new calculations. The [separate tests](test_benchmarks.py) enumerate joint cycle totals and independently compound cash to check all intervals, attainment and payback paths. A temporary rebuild tests byte equality. This is AI-assisted verification. No independent human replication is claimed.

```sh
shasum -a 256 -c proof.sha256
shasum -a 256 -c freeze.sha256
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```

Use a fresh name for a second copy. Human review would need the actual compensation and rounding rules, authorized worked, claimed and paid time reconciliations by role and shift, evidence of displaced work and staffing requirements, service and renewal terms, cost dates and budget authority. No data collection, contact, manuscript preparation or release is authorized by these notes.
