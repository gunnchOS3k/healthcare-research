# The final shift • 24-minute administrative fellowship exercise

**[Candidate packet](results/Three-votes.zip)** · [Separate scoring and worked decisions](key.md) · [Pre-run design](design.md) · [Underlying synthetic study](../../center/closeout/README.md)

Extract the three files to a local folder. Use a calculator and blank paper. Open only the first vote. Record a decision and the constraints before revealing the next round. Time each vote separately. The same person can practise alone or ask a mock panel to present the changed terms. No responses are collected. Do not use a real workplace or personal information.

The exercise assesses four skills a reviewer can observe in the response. Reconcile temporary cash and full expense. State a binding constraint. Change a recommendation when the terms change. Identify authority and protect an unresolved service obligation. A plausible choice with an incorrect calculation needs a fresh attempt. Completing this case does not establish fellowship experience.

## For the instructor after the votes

The [sensitivity grid](results/sensitivity.csv) contains 1,359 conditional settings. Across this designed grid 718 choose ten hours, 136 choose four hours and 505 require a hold. Eight hours is never the least expensive qualifying shift under this particular range of premiums. Those counts describe the grid, without probability weights or a real staffing recommendation. The model holds visit flow and wages outside the special premium fixed.

Use Python 3 in this directory. [Four checks](checks.txt) cover source reconciliation, every grid row, exact premium boundaries and the contents of the candidate-only archive.

```sh
shasum -a 256 -c freeze.sha256
python3 -B exercise.py replay
diff -r results replay
python3 -B -m unittest -v
```
