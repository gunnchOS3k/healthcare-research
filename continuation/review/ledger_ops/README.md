# Original operational tables · private verification

1 January 2027 UTC. **All 131 earlier selected numbers agreed when recomputed from the original four projects.** These occupy 32 lines. Across all 110 inventoried lines, the wider audit made 269 numerical recomputations, including the 131. It also located six individual values, 80 setting identifiers and 84 method parameters. There were no numerical discrepancies at the declared precision. References, assumptions and human review remain separate.

[Rules and dated publisher checks](design.md) · [Source fingerprints](inputs.sha256) · [All tokens](results/tokens.csv) · [Earlier checks reconciled](results/prior.csv) · [Coverage](results/coverage.csv) · [Automated checks](checks.txt)

| Original source | Inventory lines | Scanned tokens | Recomputed | Earlier comparisons matched |
|---|---:|---:|---:|---:|
| EX-01 / A01 | 28 | 125 | 58 | 40 of 40 |
| HA-01 / A02 | 29 | 146 | 68 | 40 of 40 |
| HW-02 / G03 | 26 | 130 | 75 | 24 of 24 |
| OR-01 / G05 | 27 | 149 | 68 | 27 of 27 |

## How to follow the evidence

Use inventory_line to open the physical row of [number_inventory.csv](../number_inventory.csv), then original and md_line for the document. All line numbers start at one, including headers. Source and original paths are relative to the private project root. Character counts start at one in the unmodified Unicode line. Token_number distinguishes repeated occurrences. The scanner sometimes includes trailing commas, embedded identifier digits and reference fragments. The printed form is preserved. Normalization removes currency marks, commas and percent signs, preserving the percentage-point scale and numeric sign.

For each token inspect kind, source, source_lines, field, denominator and calculation. A range includes both ends. A vertical bar joins disjoint ranges, and “minus” preserves subtraction order within one table. For HA-01 seeded reconstruction the cited frontier line is the verification target. The independent calculation uses the documented streams, recorded settings and a separate two-queue implementation. The prior comparison file carries each earlier [numeric.csv](../tables/numeric.csv) physical line, its exact source field and a second residual against that field.

Match means agreement with the stated calculation or design mapping. The 84 parameter entries include manually located constants and arithmetic implications of pinned generator and model lines. These are method descriptions, not empirical verification. Display precision uses an absolute residual of at most half a printed unit plus 0.000002 for decimal values. Integer quantities require exact equality. Earlier raw fields are checked within 0.000002. The largest absolute residual against an earlier field was 0.000000525, from averaging already rounded daily values at A01 line 45. Prior comparisons and repeated statements overlap. Do not sum them as independent findings.

## Checks that distinguish denominators

- **A01.** Inventory line 25, token 4, is a $3,500 alternative ceiling stipulated in the teaching text. The saved default is $3,600. No separate frozen alternative result was assumed. Reapplying the lower ceiling to original daily rows selects intake under the split rule and a worker under the linked rule in all six scenarios. The usual 10-minute linked replay difference is 7.770093575 minutes. An independent chronological event list verifies waits, close counts, peak resets and overruns on all 1,920 days by setting. Separate tests check pay, kits and visit counts.
- **A02.** Inventory line 52 pairs a 500-day first stream with a 1,000-day second stream. The usual 80% scale contrasts round to −0.15 and +0.22 minutes, both with intervals spanning zero. Long waits divide by visits, while the contrast weights days equally. The independent generator and resource lists verify 12 distinct reported stream, demand and scale combinations, including the two usual 80% streams. Only the original 100% run has the original daily comparison table.
- **G03.** Inventory line 358 uses 14 days for mean payroll and uncovered hours. Deferral divides accumulated waiting hours times 60 by tasks, and completion divides tasks finished by close by arrivals. The reported daily ranges instead recompute ratios within each day. A separate task-level queue reconstructs all 672 role-day records, including overtime by role.
- **G05.** Inventory line 414 uses all 1,023 scheduled bookings in 200 paired lists. The score difference divides the change in total penalties by all bookings. The residual standard error uses sample spread of each list’s change less the pooled ratio times its scheduled count, divided by the mean scheduled count times the square root of 200. A separate list replay reproduces all 7,200 daily records including rotated recoveries, cancellations, overtime and blocking. The 110.6 crossing uses a difference of 553 overtime minutes divided by five extra cancellations.

## Open review and restart

There are 439 mapped numerical matches, one separately marked stipulation and 110 non-outcome tokens. The last group consists of 94 citation fragments awaiting reference review, 14 identifier fragments and two table labels. No bibliographic correctness, written-out number, narrative interpretation, real-world validity, legal or clinical conclusion, full source-code correctness or originality judgment follows. Earlier drafts remain preserved and ineligible for automatic reuse. Title-specific rules for both primary journals remain unresolved. Independent human reproduction, disclosures, authorship, consent and permissions remain open. No submission or external sharing occurred.

The [design timestamp](frozen.txt) precedes the new comparisons. The manifest also pins six read-only implementation files inspected for parameters before the calculation. The ledger and nine tests use standard Python 3.14.7. No original model or prior comparison script is imported. Run here. Use a fresh name for any further replay. The tests also rebuild and compare bytes in a temporary folder.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest discover -v
python3 -B ledger.py replay
```
