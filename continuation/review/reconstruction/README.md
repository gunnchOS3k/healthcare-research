# Does a correct total protect the decision?

**Use scenario keys as well as file checksums.** The first test run found a real teaching defect. The GH-02 comparison initially treated 105 and 105.0 as different settings with changed cost because their printed strings differed. A numeric tie stopped the audit. After changing the selection rule to compare amounts numerically, the lesson now contrasts 105 with 55.0. The underlying data and cost model are unchanged. The correction was made after seeing this failure. It is regression evidence. It has no independent confirmatory status.

[Initial design](design.md) · [Detailed checks](controls.csv) · [Paired summary](comparison.csv) · [Related literature](../replication.md) · [Teaching rule](../../learning/guide.py)

## What the checks miss

Each of 120 comparison files was tested unchanged and under four in-memory changes. All 600 checks have a row in the detailed log. In the four rightmost summary columns a count means the method certified equality. A high count is desirable on a harmless reordering, and undesirable when the underlying information has changed.

- Reordering all rows changed 120 byte comparisons. Every keyed table and all 120 named comparisons still agreed.
- Swapping the two selected outcomes reversed 115 numerical directions and five status transitions. Each file retained its original collection of outcomes. Checking the outcome distribution or its extremes would miss every designed swap.
- Removing the second setting and repeating the first made all 120 paired answers undefined. A blank answer cannot be scored as no effect.
- Removing an unrelated row preserved every selected comparison. Full table checks rejected all 120 incomplete exports. Matching a published contrast cannot establish a complete reconstruction.

These consequences follow from the construction. The denominator is a set of selected teaching examples. It cannot estimate how often a person makes an error. Even a full keyed check cannot detect a shared model assumption or a flawed reference. Human rebuilds and external replication remain open. This is a supporting diagnostic for G20. QI01 remains a separate component.

## Reproduction

From this folder run `python3 -B -m unittest discover -v`. The checks compare the actual teaching answers to the CSV, repeat all changes and match both result tables by byte. They include a separate three-row hand calculation and the GH-02 tie regression. The mutation fingerprint covers the headerless body and the input fingerprint includes the CSV header. The code never writes back to a teaching table. The optional write mode of control.py is only for deliberately regenerating the two audit exports after a versioned change.

### Second correction

A separate measurement audit found that HC-02 had treated a non-clearing queue coded −1 as a duration for the practice subtraction. The comparison now uses two finite clearing times. The new drill compares 1 with 2 blocks, so the *difference* of −1 is meaningful even though a raw duration of −1 is unavailable. These interpretations are specific to the field. The [sentinel list](../../learning/codes.py) prevents ten case-specific error codes from entering arithmetic. The earlier control export remains in local commit cf6ae67. Repeating the experiment after changing the pair preserved all five aggregate rows.

### Contrast selection and feedback • 1 January 2027 UTC

The earlier exercise version in 3d8178e8 had 116 arithmetic tasks and four categorical tasks. After selecting one change at a time, GH-05 asks whether a comparison can be made. The 600 new controls include five categorical tasks per set of 120. The GH-02 tie test now also rejects an unknown row name or a duplicate amount for the specified pair. The original CSV inputs are unchanged. These checks address the exported data. [Browser replay](../drill_replay/README.md) separately tests what a learner can see when the answer is accepted.
