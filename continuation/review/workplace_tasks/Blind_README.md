# Masked practice · WR-05

**Give the learner only [Blind.zip](Blind.zip).** The earlier [reproduction archive](results/inputs.zip) retains the original trace names and labels. The [original guide](README.md) and that archive remain unchanged under their existing integrity record. Neither belongs in a blind attempt.

The new archive stands alone. START.txt tells the learner how to detect peaks without a generator, label file or companion worksheet. The file `readings.csv` contains only a zero-based sample index and eight columns of synthetic readings. A separate neutral identifier replaces each original name. Column positions are shuffled. Sample order within a column is preserved because changing it would change the signal. The archive contains no source grouping, pairings, generation rules, targets, key, seeds or answer sheets.

## Assessor procedure

1. Keep the entire study folder with the assessor. Supply just the masked archive in an otherwise empty workspace. Record that any participant who already saw the original material is practicing with prior exposure.
2. Collect and preserve the candidate index lists and counts before revealing the references. Expect eight codes, three minimum gaps and ten chunk settings, for 240 results. Check one record per combination. Use the measured index differences, not row positions in a spreadsheet.
3. Compare the submitted count and accepted indices with [Blind-key.csv](Blind-key.csv) and the [event spans](results/event_labels.csv) outside the archive. The code and original columns provide the join. Gap, chunk and first override use sample units. Whole means the uninterrupted series. Counted is the expected detector output. Truth is the programmed reference count. A correct implementation can differ from that reference.
4. Match each detection to the interval containing it, including the start and excluding the stop. Count intervals with zero hits as missed, hits beyond the first as duplicates and hits outside every interval as quiet. Check that counted equals truth minus missed plus duplicates plus quiet. Counts alone cannot establish that indices were assigned correctly. The independent implementation in [test_masked.py](test_masked.py) can reconstruct each index list for exact checking.
5. Ask for the boundary effect in the learner's own words. Keep any reviewer judgments separate from the numerical checks. No human attempt or measured workplace performance is documented.

Original values are deliberately unchanged. Anyone with access to the original signals can match them by value, and periodicity is observable in the readings. Masking removes answer-bearing metadata. It cannot guarantee unfamiliarity or prevent matching against an exposed reference collection.

## Offline checks

Use a fresh output folder from this directory with standard Python 3.10 or later.

```sh
python3 -B make_blind.py --output blind-rebuild
python3 -B -m unittest -v test_masked
shasum -a 256 -c Blind-proof.sha256
```

[Four tests](Blind-checks.txt) inspect the payload, verify all 9,600 original readings and changed column positions, independently derive all 240 scoring rows, rebuild both files byte for byte and verify all files listed in the previous integrity record. The generator, tests and key stay outside the learner archive.
