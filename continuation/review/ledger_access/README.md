# Private numerical review · PH-02, PH-01 and CP-02

1 January 2027 UTC • [Design and policy checks](design.md) • [Source hashes](inputs.sha256) • [Verification](verification.txt)

The three original projects were reconstructed independently from six local raw CSVs. The 14 comparison files include the compact PH-01 results.csv alongside its six detailed tables. All 15,465 saved fields in 1,104 data rows agreed at stored precision. This total includes keys, labels, classification flags and blank efficiencies. Identical input rows, settings and repeated outputs are dependent. The count describes file coverage only.

| Project | Candidate | Inventory lines | Tokens | Calculated matches | Earlier table checks | Earlier table lines |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| PH-02 | D01 | 30 | 133 | 58 | 32 | 7 |
| PH-01 | D02 | 28 | 151 | 66 | 39 | 7 |
| CP-02 | G09 | 22 | 114 | 56 | 16 | 4 |
| Total | | 80 | 398 | 180 | 87 | 18 |

The 18 lines are this subset of the earlier initiative-wide 131 selected table lines. All 87 former table checks and the three additional abstract checks agreed. The 180 reproduced counts, rates, model quantities and one inequality span 41 inventory lines, including 20 outside both earlier sets. Another 32 tokens identify reproduced settings. Ten tract labels were located using full geographic identifiers and 12 other identifiers classified. The remaining 102 reference fragments, 23 metadata tokens and 39 assumption tokens require source or methodological review. All 80 lines remain pending human review.

## Reading the evidence

- [Tokens](results/tokens.csv) uses physical inventory line and one-based ordinal as its key. The original file, original Markdown line, one-based character, table column where applicable and exact scanner token disambiguate repeated numbers. A comma at the end of a token can be punctuation. Percentage numbers are in percentage units. Denominators are counts where applicable or descriptions of the comparison base. Source paths start in the private root. Ranges are inclusive with header as line one. The difference column subtracts the unrounded computation from the printed number. Identifiers and unresolved metadata receive no numerical clearance.
- [Line coverage](results/lines.csv) distinguishes unassigned tokens from explicit unresolved external evidence, assumptions and labels. [Project coverage](results/coverage.csv) groups references and metadata into open sources. Zero unassigned tokens or arithmetic discrepancies leaves all these other checks open.
- [Reconstructed tables](results/tables.csv) lists the frozen files, keys, hashes, counts and first mismatch where present. [Previous comparisons](results/prior.csv) points into the earlier tables/numeric.csv and abstract_checks.csv by physical line. Each earlier table link was checked against the original document hash, table hash, cell, displayed number, field and fresh calculation. An abstract can cite a different saved row describing the same quantity. For G09 the prior comparison used the winning B decision and this ledger uses the B plan.
- [Independent arithmetic](audit_access.py) reads only the original project data and the identified records. It parses named input fields, recomputes rows, then compares the saved values by unique keys. The size-weighted estimator uses the three-county distribution. The digital atlas uses local counts and fixed regional denominators. The investment model uses unions of eligible tract IDs and recomputes each budget-specific choice. The legacy PH-01 compact summary receives its historical four-decimal rounding.

## Examples for a human reviewer

1. Inventory 233, D01 line 60. Integer cross-products confirm 65 populated tracts exceed both fixed regional percentages. Their 76,686 households include all households in those tracts. The separate upper bound of 16,071 sums the smaller of two marginal counts in each tract. Neither count measures observed household co-occurrence.
2. Inventory 264, D02 line 50. County household-size adjustment changes shares by at most 0.1250416819 percentage points here. The printed strict bound below 0.13 holds on unrounded data. Comparing rounded numbers could erase the inequality. Indiana aggregation excludes Chicago throughout.
3. Inventory 435, G09 line 48. Adding 3,055 and 1,707 double-counts 98 under the modeled windows. Counting the union yields 4,664. Dividing by committed 75,000 and scaling by 10,000 gives 621.87, below the A+C value 623.11. The undeduplicated 634.93 reverses that ordering. This tests a constructed overlap, with no real beneficiary, cost or access evidence.

## Recheck

Use the standard Python library in this folder with assertions enabled. The output name must be unused and local. The unit tests independently use exact shares, integer cross-products, and squared distances on decimal coordinates. A clean rebuild is compared byte for byte.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B audit_access.py repeat
diff -r results repeat
```

The procedure is retrospective and AI-assisted. It checks the retained geographic identifiers and arithmetic on supplied data. It does not establish original extract accuracy, validate the source publications, evaluate every quantity expressed in words or confirm model calibration. Validate rights, sample uncertainty, household linkage limitations, costs, routes, origins and permissions separately. The prior design and exposure of the source documents, human authorship, external review and suitability for any journal remain open. No study, manuscript, register or submitted record was altered.
