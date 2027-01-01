# How much does a small checklist miss?

B02 • HI-02 and HI-05 • private methods exercise • 1 January 2027 UTC

**Decision.** Retain a full comparison of mapped fields when making an agreement claim. A short list can flag some errors for investigation. It cannot clear a return that passed only the selected checks. Hold calls without comparable inputs separately.

[Start without solutions](Checklist-practice.zip) · [Design](design.md) · [Lesson](learn.md) · [Answer key](answers.md) · [Literature, novelty and venue checks](evidence.md) · [Source comparison](../source_match/README.md)

## What was tested

Each fictional return was paired to the reference before scoring. The [inventory](results/inventory.csv) includes 102 earlier calls, 78 held and 24 comparable. The latter contain 732 mapped values, of which 12 changes occur in nine calls. Among 21 additional, previously examined probes, only six were comparable. The remaining 15 comprise four unpaired, four ambiguous, six source gaps and one unavailable. Their absence from the detection denominator matters.

Choose a fixed set of locations per schema to flag as many altered development calls as possible. Minimize comparisons second. A different rule selects entire field names across rows. Both use deterministic tie breaking. The full reference compares all mapped values regardless of training. Counts below refer to **changed calls detected / changed comparable calls**. Costs count field checks per comparable return, excluding identity verification and transfer costs.

| Family | Rule | Checks used | Earlier calls | Known challenges |
|---|---|---:|---:|---:|
| Visit | Specific locations | 3 | 3/3 | 0/1 |
| Visit | Entire names | 8 | 3/3 | 1/1 |
| Visit | Full | 14 | 3/3 | 1/1 |
| Motion | Specific locations | 2 | 6/6 | 1/2 |
| Motion | Entire names | 24 | 6/6 | 2/2 |
| Motion | Full | 36 | 6/6 | 2/2 |

Two location checks appeared sufficient for motion because both earlier streams repeat the same changes at the same minute. Moving a discrepancy outside that minute breaks the pattern. Whole names happened to cover the new changes. Even their results depend on which tied list is chosen when the budget is smaller. See [all 106 comparisons](results/comparisons.csv), [every tied selection](results/choices.csv) and [individual outcomes](results/outcomes.csv). In the choices ledger the empty list has no rows. The random expectation uses the entire allowed budget even when the trained rule leaves room unused.

## Reproduce privately

Run from this directory with Python 3, using previously unused output names.

```sh
shasum -a 256 -c frozen.sha256
python3 -B panels.py replay
diff -r results replay
python3 -B packet.py practice-copy.zip
cmp Checklist-practice.zip practice-copy.zip
python3 -B -m unittest -v
```

[Six checks](checks.txt) include enumeration outside the selection algorithm, exact probabilities, case-level replay and independent comparison from unlabelled input values. The frozen files identify the earlier fixtures and design. They do not establish prospective registration. No human review times were collected. A comparison per location is a cost convention. These are typed projections, with no claim of live exchange, clinical correctness, standards conformance or independent human verification.
