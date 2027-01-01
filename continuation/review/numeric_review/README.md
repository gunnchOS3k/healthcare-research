# Follow a number · private review

[Open the offline index](index.html) · [Joining rules](design.md) · [Line register](lines.csv) · [Abstract crosswalk](abstracts.csv) · [Table crosswalk](tables.csv)

**Start with a worked example.** Choose a draft or filter by a figure, compare the unit to the source row, then explain which decision the number can support. Save any human comments outside generated files. Numbers on a line are the earlier inventory’s search fragments. Refer to the original line for exact spelling and context.

1. **[The rounding decision](index.html#A05-86).** The purchase and subscription values give $12,248.48 when their displayed amounts are subtracted. Keeping the full values through subtraction gives $12,248.49 after rounding. [Both calculations](../ledger_finance/results/precision.csv) stay visible. A human reviewer should select a convention and check its consistent use.
2. **[A target that equals a result](index.html#QI01-13).** The historical abstract locator found the first 95% on QI01 line 11, a requirement. The prompt’s observed value in this constructed example is on line 13, first occurrence, character 47. The next 95% describes a different phase. Both are 114 of 120. The final audit reduces 116 to 113. Those four counts describe three phases and two definitions. QI01 supplies only a component of G20.
3. **[Two measures of time](index.html#F01-15).** In the six-loss exercise, 3,150 seconds is active work. The 150 seconds at character 221 is the longest delay for a held slot under the one-minute rule. A test rejects matching a suffix of the larger number.

4. **[Does order matter?](index.html#B02-51)** Open the [file comparison](../line_context/README.md). The observations reverse, while the device in the first file moves to second place in the second file. Count changed date labels separately from changed instants.
5. **[The year in the proceedings](index.html#B05-72)** Compare the volume, pages and publication event with the [selected metadata](../identifier_audit/README.md). Then contrast [a paper that specifies the online year](index.html#G03-79).

## Reference categories

The earlier classification identified 51 bibliography lines. [Source reconciliation](../ledger_sources/README.md) found five more in D02 lines 76–80 under a combined transparency and references heading. The filter includes all 56. Both categories remain in lines.csv.

## Coverage on 1 January 2027 UTC

All 490 original inventory lines have a review route and **all remain open for human judgment**. The [original 554 comparisons](../tables/numeric.csv) on 131 lines each have one matched recheck. There are 18 result anchors, including the corrected locator above. The original [abstract file](../abstract_checks.csv) is preserved. The broader narrative work identified a rounding choice beyond the prior checks. Agreement cannot establish wording, validity, citation quality or novelty.

| Verification record | Scope |
|---|---|
| [Operations](../ledger_ops/README.md) | 110 lines, 131 earlier comparisons. Review resource accounting, comparator choice and daily denominators. |
| [Access](../ledger_access/README.md) | 80 lines, 87 earlier comparisons. Separate household estimates, travel assumptions and projected coverage. |
| [Finance](../ledger_finance/README.md) | 121 lines, 125 earlier comparisons. Distinguish inputs, calculation order, policy choices and precision. |
| [Methods](../ledger_methods/README.md) | 179 lines, 211 earlier comparisons plus 196 additional figures, settings and counts. Review [assigned questions](routing.csv) for designs and sources. |

The first pass left 88 lines without a detailed calculation or token record. The [additional route for each of those lines](added.csv) preserves the original columns. [Fifty-eight line checks](../line_context/README.md) cover 45 narrative passages and 13 other table lines. An [identifier review](../identifier_audit/README.md) covers the other 22 references and eight headings plus 45 overlapping lines. Together the two addenda supply 133 line notes. Use the filter **First 88 gaps revisited** to omit the overlaps, or **Check wording or date** to inspect two qualifications. Original search fragments can split URLs and versions. Check the intact expression before reading a fragment as a number.

Every line now has at least one record of a check, question or expression in context. A label, source pointer, comparison or successful calculation cannot certify a claim. Human review remains open on all 490 lines.

Run `python3 -B join.py` and `python3 -B -m unittest` from this folder for read-only checks. Generate a new version with `--write` only after preserving edits and rebuilding the four underlying registers. Keep review judgments separate. No text was revised in any manuscript. The proposed order Jordan A. McGee followed by Edmund Gunn, Jr. remains conditional on the authors’ decisions and qualifying work.
