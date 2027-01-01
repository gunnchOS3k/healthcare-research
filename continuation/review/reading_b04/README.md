# B04 · Which case loses a check when someone contests a hold?

**Private tabletop decision.** In the last four fictional briefs, reviewing a disputed hold clears a correct report but consumes the only available source check. Another report with a wrong recommendation goes through because both cards approved it. At the assumed four minutes per source comparison, checking the four sources directly would cost 16 minutes and resolve both. No model or human reviewer was evaluated.

[Start with the rubric and exercise](rubric.md) · [Original fields](results/fields.csv) · [Decision table](results/decisions.csv) · [Appeal table](results/appeals.csv) · [Public evidence](sources.md) · [Venue restrictions](routes.md)

## Follow the two decisions

Use D09–D12, the last two months of [AI-05](../../oversight/AI-05/challenge.md). After the existing first pass, allocate 20 additional minutes. Opening all four specialist cards uses 16. At four minutes each, one complete source check remains.

| High-priority case | First card | Specialist | Fixed register | Consequence without a source check |
|---|---|---|---|---|
| D10 | Hold | Pass | 22 of 110 late, exactly 20%. The recommendation to review is correct. | A clean brief remains held. |
| D11 | Pass | Pass | 21 of 175 late, 12%. The brief recommends review when it should say monitor. | A wrong recommendation passes. |

[Case ledger](results/late.csv). Sort high priority first. With disagreements first, D10 gets the check. With an empty scope or an internally inconsistent recommendation first, D11 gets it. Reserving a place for a D10 challenge changes the latter choice back to D10. D09 remains provisionally held for a scope error. D12 remains an unchecked but correct pass.

**The timing constraint changes this tradeoff.** Compare the same specialist and cue order, with four minutes per check and a D10 challenge. A single queue of twelve permits 48 minutes of card reads and three source checks. It checks D10, D07 and D11. D01 loses its place but stays held. All dispositions coincide with the reference, though nine cases received no source examination. Divide the same 60 minutes into 40 for the first eight cases and 20 for the last four. The first batch checks D07 and D01. The last checks D10. D11 now goes through. No appeal request was observed. These are fixed alternatives with no carryover.

## What the older evidence already established

The [historical recheck](results/history.csv) reproduced all nine original AI-05 policies and their 108 case rows, the lab copy, original field comparisons and the [earlier pass-only protocols](../oversight_limits/README.md), including 96 cost and routing summaries and 576 trace rows. The original study kept every hold. This exercise allows a hold to change after a source examination and counts the case displaced by that examination.

The register identifies ten discrepancies in 48 fields across eight briefs. The [first pass](results/baseline.csv) clears six faulty briefs and holds one clean one. Copying governance headings into a checklist supplies no further evidence about a particular brief. [The evidence map](sources.md) describes their separate role.

| Existing cards over all 12 cases | Same disposition | Both pass | Faulty among shared passes | Cohen κ |
|---|---:|---:|---:|---:|
| First and peer | 9 | 7 | 5 | 0.400 |
| First and specialist | 4 | 4 | 1 | −0.455 |

[All three pairs](results/paired.csv). Greater agreement here coexists with more shared mistakes. Kappa adjusts agreement for the observed marginal frequencies. It cannot establish correctness or professional skill. The independent [published comparison](results/public_check.csv) also illustrates how grouping two response categories raises agreement. Its participants, units and thresholds are unrelated to these cards.

## What changes the decision?

- **Capacity.** After 16 minutes of second cards in the late batch, both D10 and D11 fit at a source cost of two minutes, or at four minutes if the total budget rises to 24. Direct comparison can examine all four in 20 minutes at any source cost up to five. At eight minutes per source, the whole-batch direct cue order misses three routine defects, while the specialist cue order misses one high-priority defect and retains one clean hold. Severity and delay have no measured exchange rate.
- **Ties.** With all twelve, specialist and cue order at four minutes, D07 and D11 are checked first. Four IDs tie for the last slot. Only D10 clears the clean hold. ID order chooses D01. [All 556 possible tied selections](results/ties.csv) across the grid are unweighted.
- **A shared rule error.** Apply a strict threshold above 20% during the final check alone. Even if every source is examined, D06 can pass incorrectly at 16/80 and D10 can be held incorrectly at 22/110. D08 still has a wrong count. The correct inclusive rule remains the benchmark in every run.
- **Coverage.** Actual correction would require a later verified version. The case ledger distinguishes provisional states and final scoring. It contains no completed appeal, authorization or delivery record.

## Rebuild privately

[Design](design.md) · [Exact source hashes](inputs.sha256) · [Verification](checks.txt). From this folder with the surrounding tree intact, choose a new local name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py replay
diff -r results replay
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

Seven checks cover all 432 alternative decisions and 1,536 single-appeal variants, independent selection by exhaustive subset scoring, contingency-table agreement, malformed references and exact reconstruction. The four-field target, cards and planted errors were known before design. Partitioning the final four by time provides no independent validation sample. Costs are assumptions. No empirical reviewer timings, external model calls, invented contributions, patient data or manuscript work. B04 remains distinct from [B05's forecast ranking](../reading_b05/README.md) only at the level of this decision exercise. An independently judged task set, actual appeal outcomes and verified oversight costs remain prerequisites for stronger performance claims.
