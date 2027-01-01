# Can the written instructions actually be followed?

Private exercise audit · 1 January 2027 UTC · [Strict run](verified.json) · [Inputs and verifier versions](files.sha256)

The corrected build passed **120 of 120 drills**, covering 115 differences and five categorical answers. A learner using the stated control labels can select both readings, verify their order and submit the printed answer. Selecting the first row alone, skipping to step 2, reversing the pin and selection or clearing a required input no longer produces a successful grade. A changed setting or edited response clears previous success.

## How to reproduce

Run from this directory with Python 3, Node, Playwright on the existing NODE_PATH and Chrome installed. CHROME_PATH can point to another local Chrome executable. The command uses an isolated, offline browser context, blocks service workers and rejects non-file requests. It writes the summary to standard output. No practice records, accounts, uploads or network data are needed.

```sh
shasum -a 256 -c files.sha256
node replay.cjs
```

Use the default strict run for verification. If a later approved exercise changes the fingerprints, inspect the changes before comparing results with this checkpoint. The browser exercise test is separate from the generic studio checks. The Python reader uses only the exercises in the adjacent labs collection. It parses the two written selections, reads the printed line numbers, verifies unique matches in comparison.csv and checks the instructor arithmetic and briefing against the CSV. It calculates six-place display readings with decimal rounding. No imports from the lesson generator or quiz implementation.

In Chrome the verifier operates visible control labels and events. It tests the manual pin route, then the shortcuts and feedback, including recovery by pressing Enter. Expectations come from the files a learner can open, without querying internal quiz state. It checks a wrong sign or previous category, missing responses, incorrect numeric forms, precision, held comparisons and code explanations. The four differences affected by display precision were AI-01, WR-01, AI-02 and AI-03. The exact and screen-derived responses passed in all four. GH-05 requires the status hold. The arithmetic contrast 6.3333 is rejected.

The 276 additional readings include 249 occurrences of coded −1, 20 valid −1 visit errors, six undefined fee thresholds and one missing post-parser field. Codes are checked against the printed legends. These checks establish consistent exercise behavior for the specified cases. They do not establish scientific validity, human mastery, accessibility on a physical device or performance in a live organization.

## Earlier finding retained

The earlier display at SHA-256 `019a4b4b648021d4d15c46a11c4afaa156a5fdab928a6130450bddfd82205040` accepted a printed answer without a valid selected pair in 120 exercises. All 120 retained stale success after a setting change. The diagnostic checked 1,656 responses, including the invalid and reversed cases. The corrected strict replay added tests for skipping ahead, checking only the initial case and keyboard recovery. Counts describe scripted interactions. No person was graded.
