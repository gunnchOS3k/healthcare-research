# One year of reminders · Administrative fellowship practice

**28 minutes · Private simulation · One participant or a mock panel · Calculator and paper**

[Download the candidate packet](Panel-practice.zip). Extract both files into a private folder. Open **01-Brief.html** in a browser. Keep **02-Change.html** closed until minute 20. Each page works offline and has print styling. In paired practice the assessor can hand out the [first sheet](case/01-Brief.html) and withhold the [second sheet](case/02-Change.html) until the change. No submission, sign-in or storage of answers is involved.

The task is to make one budget request, defend who it covers and amend it after a finance update. Save each vote before opening later material. Practice once with a clean sheet before reading the rest of the instructor materials.

## After both votes

Compare the work with the separate [answer key](key.md) and [scored rubric](rubric.md). Use the five scores from the [fellowship interview guide](../rehearsal.md) on a personal copy of the [professional evidence card](../evidence.md). Record help and corrections honestly. Keep personal records outside the research tree. This case extends the [administration route](../administration.md) with a negotiation about access and budget authority. The earlier [operations committee exercise](../committee/README.md) offers a different practice setting.

## Instructor provenance

The [HF-04 experiment](../../review/payment_windows/README.md) supplies simulated inputs only. The candidate table aggregates the [booking fixture](../../revenue/HF-04/inputs/bookings.csv). The [annual comparison](../../review/payment_windows/results/HF-04.csv) supplies B and C at scale 1, high assumed response, annual $2,000 funding, and minimum phone coverage of 12 and zero months respectively. C's fictional vendor label is for role-play. The [monthly ledger](../../review/payment_windows/results/monthly.csv) supplies B's calendar. A is a reconstructed calls-only baseline for phone-only bookings. In this exercise A replaces standalone text as the incremental comparator because phone-only calls are mandatory.

The $35 incremental ceiling, restricted ability to drop text months, whole-dollar transfer limit of $50 and negotiation prompts were created for this rehearsal. Only these allowed changes are evaluated. They do not establish a system-wide optimum. Timing, teaching clarity and scoring consistency await independent rehearsal. These AI-assisted materials record no personal performance, employer standard, empirical effect, approval or authority to act.

## Offline verification

In this folder with Python 3.9 or newer, run the following checks. The standard library is sufficient.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
```

The [tests](test_panel.py) independently price all 32 text schedules under 51 possible advances, compare the two verdicts and their ledger with the private files, inspect local links, and rebuild the two-sheet archive byte for byte. [Recorded checks](checks.txt) document the run. To create an extra copy under a fresh filename, use `python3 -B build.py spare.zip`. The [packager](build.py) refuses to overwrite an existing archive.
