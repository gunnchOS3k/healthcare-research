# What the remaining numbers mean

Private technical audit • 1 January 2027 UTC • version 1

**Start with B02, line 51, inventory 126.** Both synthetic files describe the same times and measurements. Their entry ordering needs a qualification. [Writer A](../../../projects/HI-05/results/bundle-A.json) places the device first, then 12 observations in ascending order, then provenance. [Writer B](../../../projects/HI-05/results/bundle-B.json) places provenance first, the device second, and the observations in descending order. Writer B reverses its own insertion order. An exact reversal of A would put the device last. The observation and component reversals do hold. All 24 endpoints and the recording instant agree after offset conversion, although 15 calendar dates change. Clarify the intended ordering comparison in human review.

[Line findings](results/lines.csv) · [Exact spans](results/anchors.csv) · [Reference links](results/references.csv) · [Public denominator checks](sources.md) · [Pre-run design](design.md) · [Original line register](../numeric_review/lines.csv)

## Coverage

This companion adds 45 narrative and 13 other table lines to the 402 rows already carrying detail or an earlier check. Across both passes, **460 of 490 inventory rows have a detailed record**. The remaining eight headings and 22 bibliography lines have separate roles. The bibliography lines are linked through citations here. No full-verification rate follows from the counts.

The new 58 entries comprise 29 targeted replays, ten partial checks, eight scope checks, eight citation-only lines, two published sample-size checks and one qualified ordering comparison. All retain human review. A replay concerns the specific feature in the finding. It does not validate every statement in the passage.

Use the inventory row number from [the frozen register](../number_inventory.csv), where the header is row 1. Line and column positions count from 1, including Markdown punctuation. Both ends are inclusive. Line hashes cover UTF-8 text without its line ending. The 183 spans cover every digit in the 58 source lines exactly once, including the superscript exponent, grouped thousands, signed offset, model labels, software version and repeated citations. Number words are outside this span convention. The line findings cover additional quantities expressed in words. Evidence paths in CSV files resolve from this directory. The earlier review questions and human limits remain visible.

## Checks worth repeating

| Document | Lines | Independent observation and boundary |
|---|---:|---|
| A04 | 7 | Pooled exit rates are 5.2% and 7.8% despite a −1 percentage point contrast in each unit. A one-step mix change contributes only 0.6 point. Reversal requires at least two steps in the opposite direction, giving 45 of 121 pairs for each nonzero shift. No joint survey and exit history establishes who left. |
| B02 | 8 | Logged edits separate four paths with 19 trials each. The two plausible changes correspond to +0.1 degree per second or −1 packet. Only baseline payloads and outcome logs were checked. Independent validation and fresh mutation replay remain open. |
| B03 | 9 | All 2,304 audit rows agree. A first-minute residual equals 57,002 − 57,000 + 54 = 56 ms. Row, strict and reconciled credits are 10, 6 and 8. No retained identity in the full edit set lands exactly on 50 or 250 ms. Valid-looking label swaps can escape detection. |
| B05 | 3 | All 1,792 predictions reproduce. Third and fourth neighbor distances tie on 95 of 448 area-days. Favoring the longer lag in ties changes 76 forecasts. This sensitivity does not represent data release delays. |
| C01 | 10 | A complex-step derivative reproduces 3,600 stored components. The pulse gyroscope X RMS distinguishes switching at sample 100 from either adjacent index. The 41 quarter-turn pulse trials check adjacency and percentile rank. The separate [published matrix discrepancy](../signal_reference/README.md) remains open. |
| F01 | 13 | All 5,400 sessions and 90 summaries reconcile. Exactly 495 held-slot entries land at 180 seconds. They count in the denominator and stay outside strict breaches. Several shifts share a schedule. The durations remain hypothetical. |
| QI01 | 8 | The revised phase meets both inclusive limits at 114/120 and one extra minute. Three follow-up corrections reduce 116/120 to 113/120. All 150 sensitivity rows reconcile. A corrected baseline and independent G20 reproduction are absent. |

## Reproduce privately

Run `python3 -B -m unittest discover -v` here for 11 tests. They regenerate all three CSVs in a temporary local directory, compare every byte, and independently challenge selected calculations. Run `python3 -B audit.py` to rebuild only these generated CSVs. Python 3.14.7 was used with standard-library modules. A04 syntax also parses under the Python 3.9 grammar setting. That is insufficient to certify operation on Python 3.9.

[Input manifest](inputs.sha256) freezes 68 files including the design, source documents and prior ledgers. [Review plan](plan.tsv) supplies curated questions, scope, locators and limits. [Audit](audit.py) verifies joins, identifiers, citations and spans. [Replays](replay.py) read original files without running or importing the studies. Exact ratios, integer clocks and decimal differences are used when applicable. Rounded fields allow half a last displayed unit plus a floating tolerance of 10⁻¹¹. Stop and investigate a changed fingerprint before issuing a new version.

No historical draft or shared register was changed. This AI-assisted technical check establishes no human contribution, reviewer independence, external validation, publication status or permission. Retain [the existing outlet and human review restrictions](../ledger_methods/routes.md).
