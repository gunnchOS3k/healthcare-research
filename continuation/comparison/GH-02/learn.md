# GH-02 • Which party bears excess cost?

1. Explore. Compare a 50% share and a cap of 30 on both aggregation levels. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open claims.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. For each claim subtract allowance from actual cost. Apply the chosen loss share (0, 50 or 100%) to positive excess and cap the transfer at 0, 30 or 150 units. Apply once to each case or once to the net portfolio. Report provider net cost after transfer, payer extra payment and provider margin. Allow profitable individual cases.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-02.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Excess costs are 40, −20, 120, 0 and −35. At 50% with a 30 cap, case transfers total 20 + 30 = 50. A single portfolio cap permits 30 on net excess of 105. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Remove the binding cap by setting it to 150. Do losses still differ? Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?
