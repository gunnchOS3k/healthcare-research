# VC-01 payment comparison

Private teaching supplement, 1 January 2027 UTC. [Open the workbook](outputs/01a2b581-2f54-7b63-9dc3-7d74c9c7b6fa/VC-01.xlsx) on a copy and follow the [exercise](practice.md). Save your reasoning before reading the [worked answers](answers.md).

The same fictional provider delivers 1,200 visits under two payment rules. The starting terms give the linked contract $4,131.20 more operating margin for the service year. At the end of month 12 it holds $24,494.40 less cash. The chart tracks cumulative earned margin through the service year. The adjoining cash columns run through month 16 to include later receipts and settlement. A negative cash balance represents an unfunded shortfall. The calculation assumes service continues without financing costs or lost payments.

## Using the file

The **Summary** tab opens on the fixed per-visit comparator and the linked terms currently being tested. **Terms** contains the only four intended controls, in C8:C11. Choose the linked lag, share of the spending difference and spending scale from the lists, then enter opening cash in whole nonnegative dollars. The controls use whole percent values. Enter 50 for half. **Calendar** shows one shared schedule for both contracts with a fixed cutoff, two monthly payment paths and a single settlement.

The status in Summary D20 checks inputs. If it requests review, fix Terms first. Calculations stay visible and can be misleading until inputs are restored. The formulas assume the original ordered service months, expenses and fixed contractual rules remain intact. Excess outside spending creates a payment obligation. It does not add a second operating expense.

| Workbook location | Original evidence | Use |
|---|---|---|
| Terms B22:F33 | [Monthly inputs](../../../projects/VC-01/months.csv), rows 2–13 | All 60 numerical fields, including month and the process measure in whole percent |
| Terms C8:C11 | [Original 208-formula worksheet](../../../projects/VC-01/starter.csv), S2:V2 | Defaults of 3, 50, 100, 30000 |
| Terms G8:G16 and Calendar | [Original calculation](../../../projects/VC-01/run.py), scenario and workbook functions | Rates, benchmarks, cutoffs, cost, rounding, settlement and lag rules |
| Verification only | [28 summaries](../../../projects/VC-01/results/summary.csv) and [448 monthly entries](../../../projects/VC-01/results/cash.csv) | Independent targets for checking the live formulas. No imported results drive a calculation. |

The existing [project](../../../projects/VC-01/README.md) stays unchanged. The [source review](../ledger_sources/finance/README.md) explains why the fictional lag and incentive schedule have no empirical calibration. The [arithmetic audit](../ledger_finance/README.md) separately addresses the historical tables. No real contract terms, people, approvals or authorship claims enter this supplement.

## Rebuild and verification

Run from this folder. The first command checks the delivered file using the Python standard library alone. The next commands require the local bundled Node and Python dependencies, the spreadsheet tools and the original project tree. The last command replaces the generated workbook. Keep learner edits in a separate copy.

```sh
python3 -B -m unittest -v test_workbook
python3 -B workbook.py
python3 -B workbook.py --build --preview
```

The local environment uses bundle 26.1130.10127. Set `CODEX_RUNTIME` to the dependencies directory and `SPREADSHEET_SKILL` to the folder containing `container_tools` if these locations differ. The runner creates a temporary dependency link for the JavaScript builder. The preview option pauses with five local images available for inspection. Press Return after reviewing them. The runner discards only its scratch folder. It performs no download or remote calculation.

The builder uses the local artifact tool for typed conversion, native Excel formulas, formatting and chart creation. The runner fills otherwise empty chart caches from those same formula cells, sets gridlines and indentation, and preserves the native series links. Workbook metadata can vary between exports. Compare formulas, figures and chart references across builds.

**Checks completed.** Seven local tests check the saved inputs, formula links, source records, cash identities, chart data, controls, file structure and worked comparisons. The spreadsheet engine reopened the file, recalculated the fixed comparator and all 27 linked combinations, and checked all 11 summary outputs and eight ledger amounts per period. Unused service cells after month 12 count as zero flows. The numeric tolerance is 0.0000001 in dollars or margin fractions, with the reference percentage converted to a fraction. The test also changed the final process measure, cost, lag, spending, share and opening cash. It exercised missing and invalid inputs, month order, the opening balance threshold, zero revenue and zero margin, then restored the initial values in memory.

Saved-sheet style, print settings, direct links, subtotals and formula scans passed. The three reopened sheets and chart were visually reviewed in the bundled renderer. Desktop Excel behavior, local print preview and printer pagination have not been verified. Check recalc, dropdowns and print layout there before sharing a copy. The model has no external workbook links and requires no macros.
