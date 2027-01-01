# Tracing draft tables to the frozen outputs

Run `python3 -B continuation/review/tables/reconcile.py` from the private root. It checks the stored audit without writing. [Design and precision](design.md) • [Numeric comparisons](numeric.csv) • [Review queue](queue.csv) • [Abstract cross-checks](../abstract_checks.csv)

The retrospective comparison covered 554 numeric comparisons on 131 source lines across all 17 standalone teaching drafts and QI01. All selected comparisons agreed within the stated precision. Some cells are checked against several settings, most notably the consolidated purchasing thresholds. A numerator and denominator count as two comparisons. This count does not represent 554 independent findings.

For a worked review, filter numeric.csv for HA-01 and Markdown line 53. The first mean difference uses frontier.csv, the second uses recheck.csv. Both long-wait percentages use frontier.csv. Compare visits and day counts separately. For RA-02 check that the chosen calendar and the two spending rules use the same $130,000 and 84-hour limits. For QI01 the nominal phase completion and later reclassification describe different outcomes. Keep both. The QI component cannot stand for G20.

Each row carries the draft and dataset digests, source lines, field or calculation, printed token, residual, tolerance and initial verdict. The 490-line queue is a routing aid covering numeric passages, including bibliographic entries. No passage receives automated scientific clearance. Review denominator labels, direction, scenario descriptions, untested fields, captions, prose and external claims independently. If the source changes, keep the previous audit, inspect differences and rerun with `--write` only after preparing a new version. The original results remain unchanged.
