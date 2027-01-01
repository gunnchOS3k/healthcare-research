# GH-03 • Are exchange indicators comparable?

1. Explore. Compare test-b and test-d with the reference. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open indicators.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. Use the US-reference as a metadata target. Compare every other row on year, action, population frame and boundary. Require a nonmissing percentage in both the year-only and all-fields policies. Count each mismatch and flag false alignment when the weaker check passes despite differences. Rows marked test are artificial.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open GH-03.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Test-b has the same year but a different action. The weaker check would compare it. Test-d aligns on all four fields and has a value. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Erase the value on test-d. Does full field agreement suffice? Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?
