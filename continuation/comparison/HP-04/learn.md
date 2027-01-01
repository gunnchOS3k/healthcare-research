# HP-04 • What fee would cover the whole schedule?

1. Explore. Compare $45 at 20% denial with and without a month of delay. Predict one difference before changing the settings. Write down the denominator.
2. Explain. Open demand.csv as a comma-separated sheet with the first row as headers. Keep identifiers as text. For six months, spend $2,400 a month plus $12 per visit. Floor monthly paid visits after denying 0, 20, 35 or 100%. Cross fees of $30, $45 and $60 with same-month or one-month receipt. Start at zero. Report the minimum level fee to cover cumulative costs rounded up to cents, month-six cash, final receivable, lowest closing balance including opening, and final cash after receipts. Use undefined when no claims pay.
3. Reproduce. From continuation/comparison run `python3 -B run.py /tmp/visit-replay` in a fresh destination. Open HP-04.csv and trace one setting to the source.
4. Rebuild with guidance. Create one column for each decision test. Apply each rule separately before calculating the combined measure. Five hundred visits cost $14,400 plus $6,000. Four hundred pay. The level fee required is $51. At $45 the final deficit is $2,400. If your row differs, check strict inequalities, excluded cases and the level at which you added values.
5. Rebuild alone. On a new day use only the practice ZIP. Prepare a fresh result file. Compare row counts, then individual decisions with the reference. Save discrepancies separately.
6. Extend. Delay collections by one month at $45 and a 20% denial rate. How much of month six is still due at close? Record the new assumption and check a boundary row first.
7. Originate and defend. Present an alternative decision rule, a case where it fails, one excluded group and one way to test it independently. Explain who has authority to verify the underlying source.

## Self-check
Can you reproduce the example arithmetic or classification? What changes in the extension? What should the administrator verify first?
