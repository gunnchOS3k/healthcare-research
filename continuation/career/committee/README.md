# Fellowship practice · A finance and operations committee vote

[Open the offline practice kit](Committee-practice.zip) · 32 minutes · Calculator or spreadsheet · One or two participants

**Practice privately.** Extract the ZIP into a new personal folder and open START.md. Keep the other instructions closed until minute 18 and minute 26. Use the daily activity records and queue totals to make a funding request, defend it, then respond to two changes. Save the initial analysis before revising it. Work only with the supplied synthetic data. Record your own reasoning, corrections and assistance. No personal achievement or assessed result is recorded here.

The ZIP contains three instructions and four plain data tables. It needs no website, code, account or companion file. For a two-person exercise, the assessor can hold the change and reserve instructions until their scheduled times. In solo practice the timing relies on the participant. The packet contains no solution, scoring sheet, executable, record-level identifiers or complete budget totals.

**After the attempt**, compare your work with the [hand calculations](key.md), then use the [assessor sheet and committee objections](assessor.md). Keep any scores and personal feedback outside this folder. These are AI-assisted teaching materials. The decision rules, funding limits and deadlines were chosen for this exercise. They do not represent an employer, fellowship selection standard, permission to access records or an operating recommendation.

## Instructor reproduction

The [center simulation](../../center/capacity/README.md) supplies four rosters with 16 early requests, four late requests, 30 desk minutes daily and either zero or 120 minutes of terminal downtime. A through D map to relief start and reservation order as 16 first, 16 last, 19 first and 19 last. The [export](build.py) selects only the necessary aggregate fields from daily, office and groups tables. It changes zero-based day numbers to days 1–3 and converts absolute desk minutes to local clock times. Existing scenarios remain unchanged. This is a decision exercise on fixed simulated outputs. A changed eligibility threshold does not recalculate staffing, real research access or service effects.

Run these checks here with Python 3.9 or newer and the standard library. Use a fresh name when rebuilding the archive.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B build.py copy.zip
cmp Committee-practice.zip copy.zip
shasum -a 256 -c proof.sha256
```

The [five tests](test_committee.py) reconstruct eight ledger rows from the learner packet, compare them with both key tables and the underlying simulation, vary the funding boundary and audit floor, reject timing and denominator errors and reproduce the exact ZIP. [Recorded checks](checks.txt) address the materials. An independent learner has yet to check the timing and clarity.
