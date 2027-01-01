# Numerical provenance · Four original studies

Private audit, 1 January 2027 UTC. All **15 frozen output tables**, 10,097 data rows and 129,762 cells matched independent recalculation or exact key and category checks. The earlier 125 selected comparisons across 36 lines and four separate abstract checks matched. These are overlapping checks. No manuscript, prior evidence or register was changed.

**One precision decision remains.** A05 line 86, numeric inventory line 111, reports a five-year net present value difference of $12,248.48. Subtracting the two stored monetary amounts gives that value. Subtracting before rounding gives $12,248.486753878… or $12,248.49. The latter also equals the discounted annual fee difference of $22,000 over years 1–5 less $83,000 upfront, rounded once. Preserve both routes for human review of the intended convention. The original tables themselves agree. [Two calculation orders](results/precision.csv)

| Study | Original rows | Inventory lines | Prior table checks |
|---|---:|---:|---:|
| HF-01 / A05 | 411 | 38 | 42 |
| VC-01 / G04 | 476 | 31 | 25 |
| SC-01 / G01 | 6,348 | 28 | 24 |
| RA-02 / G13 | 2,862 | 24 | 34 |

## Read the evidence

[Line index](results/lines.csv) preserves all 121 lines in scope from the [490-line inventory](../number_inventory.csv). [Token ledger](results/inventory.csv) covers 534 whitespace-delimited token occurrences exactly as indexed. There are 316 keyed comparisons, 83 matching derived calculations, 21 matching input values, one precision decision, 16 protocol or unit conventions and 97 reference or context items still requiring interpretation. The latter include identifiers, citations, headings and version text. Protocol entries transcribe assumptions and cannot establish their validity. Each line still requires human review in context, including signs, missing numeric expressions in words, scope, scenario labels and denominators.

[Earlier checks](results/prior.csv) identifies exact source lines in [selected checks](../tables/numeric.csv) or [abstract checks](../abstract_checks.csv). Repeated switch references share printed tokens. [Table audit](results/tables.csv) records original source hashes and key columns. All CSV locations count the header as line 1. Markdown and token positions start at 1. A range with a hyphen includes both endpoints. Space-separated locators name individual lines. Project paths are relative to the private root. JSON inputs use named fields.

[Reconstruction](recalc.py) uses capped linear segments for discount thresholds, cumulative cash balances, a running demand deficit for lost sales, paired second moments for simulation error and explicit month tuples for grant portfolios. Original methods and earlier results were visible. The code imports no prior model or answer scripts. It compares exact strings and numeric values at stored precision, with decimal half-even rounding, cents for HF-01 cash, three decimals for thresholds, six for VC-01 margin percentages and eight for SC-01 summaries. Integer, Boolean and missing fields are distinguished. [Claim mappings](audit.py) apply the printed token's precision without intermediate rounding unless a grid choice requires cents. Original random paths use the same Python random stream by design. This provides no independent empirical validation or editorial clearance. [Design](design.md) · [Policy boundaries](policy.md)

## Reproduce offline

Run from this directory with Python 3.10 or newer and its standard library. The optional export must use a fresh directory. The tests rebuild the five audit files in temporary storage and compare bytes. [Eight checks](checks.txt)

```
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
python3 -B audit.py replay
shasum -a 256 -c proof.sha256
```
