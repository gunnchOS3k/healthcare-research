# Data catalog · private build

[Inputs](inputs.csv) contains 171 files across 120 reconstruction kits, with byte count, SHA-256, format, CSV record count or top-level object keys where applicable. It describes the learner assignment. An instructor experiment can require additional inputs. Read [the execution paths](../audit/applied_rebuild.csv) for the corresponding source and output digests. A digest identifies a version. It does not confer permission to distribute data.

[Output schema](fields.csv) lists 934 columns across the comparison exports. Filter by project and purpose. Match complete input keys, including every control in a multi-control case. A reading drill selects one outcome for practice. Other columns can contain costs, status labels, category codes, counters, confidence limits, operational outcomes or trace descriptions. Storage type is inferred from file values. A numeric code can denote a category. Check the corresponding case documentation for units, formulas and interpretation before computing with it.

## Missing, inapplicable and signed values

- The catalog flags 255 status cells including six explicitly undefined HP-04 thresholds. [The field map](../learning/codes.py) explains the remaining −1 codes. Leave them out of numerical summaries, preserve the number and reason, and check cases with infeasible or unbounded decisions separately.
- HC-02 uses −1 for non-clearance. HE-02 can have a genuine signed count error of −1. HW-01 can have a valid negative percentage-point gap. Subtracting a larger duration from a smaller one can also yield a valid negative number.
- The sole empty field in HI-02 is the post-parser field name for the dropped-class trial. Both structural checks rejected it and no second-stage field was available. Keep it missing. HF-02 records a literal none for no payoff year. Status text of this kind is retained as text. The numeric marker count does not include every categorical failure.
- This catalog is a schema audit of the guided exports, not an adjudication of subject-level missing data or comparability across studies. Never join survey marginals to fictional records as individual evidence.

Run `python3 -B continuation/catalog/check.py` from the private root. It verifies CSV widths, fingerprints, indicated status fields and both selected practice readings against the packaged data. It reads the practice archives directly. Use its write mode only to refresh these generated indexes after a reviewed version change.
