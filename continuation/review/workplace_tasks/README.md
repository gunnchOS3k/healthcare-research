# Workplace tasks · Projects 82–84

Private follow-up, 1 January 2027. The [motion](../../movement/README.md) and [office](../../ergonomics/README.md) pilots are separate fictional studies. A single explicitly hypothetical template calculation links two sets of counts. No worker, measured movement, recorded speech, clinical work or payroll event appears here.

[Input-only practice kit](results/inputs.zip) · [Seven-stage exercises](learn.md) · [Solutions](answers.md) · [Frozen design](design.md)

## WR-05 · Repetition-count error report

[120 comparisons](results/WR-05.csv) · [Per-task errors](results/errors.csv) · [640 labeled event intervals](results/event_labels.csv) · [Original signal](../../movement/WR-05/inputs/signals.csv)

The controls are pace, B pause in seconds, minimum accepted spacing in seconds, file window in seconds and initial offset in samples. Each file restarts the run detector and spacing rule. A full minute with offset zero is the continuous reference.

| Fixed pace, B pause 20 s, one-second files | A count | B count | Missing events | Extra detections | Ranking reversed |
|---|---:|---:|---:|---:|---|
| 0.25 s spacing, offset 0 | 60 | 80 | 0 | 0 | No |
| 0.25 s spacing, offset 10 | 120 | 80 | 0 | 60 | Yes |
| 0.55 s spacing, offset 5 | 119 | 80 | 40 | 99 | Yes |

Moving the boundary ten samples splits each A pulse into two files. Resetting the detector accepts both pieces. At the five-sample offset with 0.55-second spacing, B alone has the correct total of 80 despite 40 missed events and 40 duplicate detections. Score identities before trusting totals. The labeled fixture is a programmed signal. It cannot establish accuracy on measured work.

## HW-05 · Equal assignment, different schedules

![Two balanced rotation calendars](results/rotation.svg)

[36 decisions](results/HW-05.csv) · [All selected schedules by block](results/calendar.csv)

Select handoff count, minutes lost per worker and priority. A roster assigns each worker 14 productive scheduling blocks. With six handoffs of two minutes per worker, both selected plans spend 24 person-minutes exchanging work. Minimizing unfinished work yields a longest assignment of 90 minutes and six tasks pending. Minimizing that assignment first gives 58 minutes and eight pending. Idle time can end actual work before the assignment ends. The calendar records both maximum-run inputs. Neither is a measure of physiological strain.

**Separate C05 transfer check.** In the [864 arithmetic comparisons](results/transfer.csv) each completed scheduling minute represents a synthetic A or B minute, switching templates halfway through the productive blocks. With one exchange, no lost minutes, throughput priority, sequence AB, fixed pace and a B pause, true template totals are 11,160 and 16,640. At 0.55 seconds separation they are estimated as 11,160 and 9,152. Strict worker ranking reverses in 280 of the 864 settings. Those settings reuse selected rosters and signals. The count is a sensitivity result, with no interpretation as a prevalence or worker-level measurement. Real evaluation requires labeled, synchronized task observations, placement and pause validation, independent sensor checks and a justified workload definition.

## EX-03 · Administrative correction paths

[Offline interactive mockup](results/workflow.html) · [Time and fee budget](time_budget.md) · [144 comparisons](results/EX-03.csv) · [96 first interruptions](results/example.csv)

Select uptake percent, repair seconds, interruption frequency, recovery policy and available control mode. Zero interruption frequency means none. With full intended uptake and every second mismatch interrupted, 210 repairs stop midway. A checkpoint and text access leave 640.53 net minutes at 60 seconds per correction. Voice restart leaves 441.13. Both remain below fee recovery under the illustrative conversion assumption. Checkpoint with only voice access holds 210 entries. An incomplete route has no annual savings estimate.

F02 requires observed time, verification, training, fee and paid conversion evidence. G19 needs real prototype behavior, independently reviewed recovery and cancellation paths, accessibility checks and authorized human evaluation. The offline mockup has no recording, storage or system integration.

## Verification

The [source fingerprints](freeze.sha256) and [control ledger](results/controls.csv) cover all 23,407 earlier result rows. [Ten checks](test_tasks.py) verify interval labels, event matching, unrestricted cut-point enumeration followed by balance checks, queue totals, transfer arithmetic, correction limits and clean byte rebuilding. If Node is installed, all 24 example interactions also run in a simulated document. This does not test physical devices. See [recorded checks](checks.txt).

Run here with standard-library Python 3.9 or newer. The last command is optional and requires a fresh output path.

```sh
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py --output replay
```
