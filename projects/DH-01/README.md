# DH-01 · When should someone review motion data?

**A synthetic implementation study.** A research team receives one-minute summaries from a fictional Edge I/O wearable. A coordinator must check whether enough packets arrived. Would a shorter list of review events save effort, and what might those savings cost in delay?

| Choose your route | Materials |
| --- | --- |
| Learn the workflow | [Step-by-step lesson](learn.md), [12-minute input](windows.csv) and [starter script](starter.py) |
| Advise the research lead | [Decision memo and implementation plan](memo.md) |
| Read the study | [F01 working manuscript](F01.md) |
| Rebuild independently | [Blank assignment](challenge.md) and [worked checks](answers.md) |
| Audit the calculation | [Model](run.py) and [tests](test_review.py) |

In the short exercise, grouping four minutes into a review reduces 12 events to three. In the one-hour experiment, an analyst must actually do the work. A group can sit in a queue before anyone starts. The best policy depends on setup effort, how losses cluster and how much delay the research team can accept.

## Reproduce the reference

Use Python 3.9 or later and its standard library. No hardware or network access is involved. From this project folder run the tests first, then write the results to a separate folder.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-run
```

Running `python3 run.py` without an output argument replaces the four tables in results/. The original 12-minute [scheduling-only comparison](results.csv) remains for continuity. The tests check that the example matches it.

## Read the inputs and outputs

[windows.csv](windows.csv) has one row per minute. The end minute is relative to session start. The mock transmitter expects 60 packets per minute. Received counts range from zero to 60. The final column is a single-axis synthetic mean absolute angular speed in degrees per second. Zero is a recorded value. A blank at minute 7 means no measurements arrived. The speed column is checked for consistency and excluded from the scheduling arithmetic.

| Table | Unit | What to audit |
| --- | --- | --- |
| [Short trace](results/example.csv) | 48 window rows | Two thresholds × two schedules × 12 minutes. Processing time is zero. |
| [Clock detail](results/burst.csv) | 180 window rows | One six-minute loss burst at the beginning, 95% cutoff, 45 seconds of setup, three schedules. |
| [Session ledger](results/sessions.csv) | 5,400 one-hour replays | Five patterns, two cutoffs, three schedules, three setup assumptions and 60 start offsets. |
| [Summary](results/summary.csv) | 90 settings | Outcomes across all offsets. Each setting has a fixed review count, held count and active work per session. |

**Input keys.** pattern identifies the synthetic loss arrangement. shift moves the original pattern forward by 0 through 59 minutes around a repeating clock. threshold_pct is either 90 or 95. A 95% cutoff accepts 57 or more of 60 packets. width_min gives the number of expected minutes per review. setup_sec is paid in active seconds per review event.

**Window rows.** minute is one-based. packets counts data received. held equals 1 if the window needs investigation. ready_sec is the last slot end in the batch. start_sec is when the reviewer is free to begin. finish_sec is when the whole batch is released. lag_sec measures time from the window end to batch completion. Times use the session start as zero.

**Session and summary rows.** reviews counts batches. held counts exceptions. work_sec counts setup, inspection and exception handling once per batch. mean_lag_sec covers all windows. worst_hold_sec covers only held windows. breaches counts delays strictly over the invented 180-second target among held slots. breach_pct pools those counts over all held slots across offsets. A blank worst delay or fraction means no held windows. overrun_sec measures the final completion after the nominal session end. max_overrun_sec is the largest overrun across placements.

## Scope

All timing, packet counts and rules are invented for teaching. No real person, hardware test, alert, diagnosis or EHR connection is involved. The model does not establish whether any motion feature is useful, whether a threshold is appropriate, or how a care team should respond. See [F01](F01.md) for background on the measurement and workflow assumptions. Keep learner contributions and any proposed future study separate from these AI-assisted reference materials.
