# Lighting choices • worked key

Open this after attempting the [independent exercise](learn.md). All amounts are fictional.

## 1 · Define the boundary

Entry, garage, office, records and hall cover lighting only. No HVAC, plug loads, occupancy response, peak-demand tariff, maintenance or financing is represented. A one-time commitment tests whether a set fits the cap. An annual energy charge prices kWh. Neither the avoided amount nor its ratio to capital establishes an investment return.

## 2 · Repair the baseline

All areas stay in both totals. With full hours, no fee and immediate upgrades to garage and records, use budget **S0G1E1-2.8** in the [area ledger](results/areas.csv).

| Area | Before kWh | After kWh | Saved kWh | Before $ | After $ | Job $ |
|---|---:|---:|---:|---:|---:|---:|
| Entry | 16,000 | 16,000 | 0 | 2,400 | 2,400 | 0 |
| Garage | 27,000 | 14,400 | 12,600 | 4,050 | 2,160 | 4,600 |
| Office | 10,500 | 10,500 | 0 | 1,575 | 1,575 | 0 |
| Records | 8,160 | 3,060 | 5,100 | 1,224 | 459 | 1,800 |
| Hall | 15,000 | 15,000 | 0 | 2,250 | 2,250 | 0 |
| **Total** | **76,660** | **58,960** | **17,700** | **11,499** | **8,844** | **6,400** |

At half garage hours, before loses 13,500 kWh and after loses 7,200 kWh. The same plan takes 63,160 to 51,760 kWh. Charges move from $9,474 to $7,764. Only $1,710 is avoided. Comparing the full-hours baseline with this half-hours outcome would wrongly credit the upgrade for reduced use.

## 3 · Set the cap

Five independent yes/no choices give 32 masks. No change costs nothing and saves nothing. Garage plus records has mask 2 + 8 = 10. It leaves $100 at a $6,500 cap with zero fee. A $500 fee raises cost to $6,900, exceeding the cap by $400. At the same fee the garage alone still costs $4,600.

## 4 · Compare feasible choices

At $6,500, zero fee, full hours, immediate starts, 13 feasible masks in order are **10, 17, 20, 24, 5, 9, 2, 12, 16, 1, 4, 8, 0**. Halving garage hours alone shifts the winner to entry plus hall (mask 17). Savings are 8,000 + 9,000 = 17,000 kWh. The former winner saves 11,400 kWh. At half hours in both areas office plus hall (mask 20) wins.

## 5 · Check timing without changing hours

At $6,500 and no fee the winning mask stays constant within each path as the gap grows. Cells give year-one saved kWh.

| Garage hours | Entry hours | Mask | Simultaneous | One quarter | Two quarters | Staged order |
|---|---|---:|---:|---:|---:|---|
| Full | Full | 10 | 17,700 | 16,425 | 15,150 | Garage then records |
| Full | Half | 10 | 17,700 | 16,425 | 15,150 | Garage then records |
| Half | Full | 17 | 17,000 | 15,000 | 13,000 | Hall then entry |
| Half | Half | 20 | 15,000 | 13,500 | 12,000 | Hall then office |

Full hours with a two-quarter gap give 12,600 + 5,100 × 2/4 = 15,150. The records room uses 5,610 kWh, halfway between 8,160 and 3,060. Five-area use is 61,510 kWh, costing $9,226.50. Deferred savings are 2,550 kWh worth $382.50 under this rate.

## 6 · Choose a fixed sequence

At the same cap and zero fee the nominal rule picks mask 10. The floor and regret rules both pick mask 20. For two-quarter spacing, mask 10 in nominal order saves at least 8,850 kWh and can trail by 4,150. Mask 20 with hall first always saves 12,000 kWh and can trail by 3,150.

At $9,500, zero fee and two-quarter spacing the chosen mask is 18 for all rules. With garage first, full-hours savings are 12,600 + 4,500 = 17,100 and half-garage savings are 6,300 + 4,500 = 10,800. With hall first, the corresponding values are 9,000 + 6,300 = 15,300 and 9,000 + 3,150 = 12,150. The path benchmarks in table order above are 17,100, 17,100, 13,000, 12,150. Largest gaps are therefore 2,200 and 1,800. Reordering after seeing hours would violate the fixed commitment.

| Choice family | Comparisons per gap | Changed mask at one quarter | Same mask, different recorded order | Changed mask at two quarters | Same mask, different recorded order |
|---|---:|---:|---:|---:|---:|
| Known path | 36 | 1 | 17 | 15 | 6 |
| Nominal | 9 | 1 | 3 | 5 | 0 |
| Floor | 9 | 0 | 6 | 3 | 3 |
| Regret | 9 | 1 | 5 | 3 | 3 |

Each gap is compared with simultaneous starts. Simultaneous order is a numeric tie convention. Its change alone does not measure a scheduling gain. Of the 15 known-path mask changes at two quarters, 12 strictly improve savings over the prior mask optimally reordered. Three select cheaper tied plans. For example at $9,500, zero fee, half garage and full entry, masks 17, 25 and 21 all save 13,000 kWh. Any third job starts beyond year one, so the $6,450 two-job plan wins on cost.

## 7 · Rebuild and defend

Check the first result independently using 80 × (75 − 40) × 4,500 ÷ 1,000 plus 30 × (80 − 30) × 3,400 ÷ 1,000. Multiplying 17,700 by 15 gives 265,500 cents, exactly the $2,655 charge difference. Reject any estimate that skips unchanged areas or applies a multi-area fee to each row. A facilities reviewer would need metered lighting hours by season, lamp inventories and equivalent service, actual pricing and tariff terms, installation windows, labor interactions, equipment life and maintenance evidence. No such validation has occurred.
