# HQ-05 · When a complete checklist still falls short

**Synthetic process improvement case.** A director wants a faster, more reliable discharge form. The team added a prompt, removed duplicate steps and then audited a later period. Decide whether any version justifies a wider test.

First use the [learning guide](learn.md), [original weeks](weeks.csv) and [follow-up audit](audit.csv). Save a prediction before consulting the [briefing](memo.md) or [QI01 manuscript](QI01.md). Finish with an [independent rebuild](challenge.md) and the [answer key](answers.md).

## Protocol and data dictionary

One fictional unit contributes 16 weeks in four successive periods. Baseline uses the original form. Prompt adds a completion reminder. Revised combines redundant reminders into one review. Followup retains the revised process and separately checks filled forms for a fictional content error. All numbers are invented, including the four additional audit weeks. The follow-up period is an illustrative stress test.

| Field | Meaning |
| --- | --- |
| week | Consecutive week from 1 to 16 |
| phase | baseline, prompt, revised or followup, in four-week blocks |
| eligible | All forms expected in the period, including incomplete forms |
| complete | Forms with every required field filled |
| total_minutes | Summed administrative processing minutes across all eligible forms, excluding the separate audit |
| invalid_complete | Filled forms failing a content check. Available only for weeks 13–16. Earlier weeks were never audited. |

The committee's teaching rule requires at least 95% completion and no more than one additional minute per eligible form relative to the weighted baseline. The audit replaces the numerator with verified complete forms. Eligibility remains fixed. No clinical accuracy, care quality, safety or patient outcomes are known.

## Reproduction

Using Python 3.9 or newer, open a terminal in this folder. [The program](run.py) and [tests](test_quality.py) need no packages, access credentials or random draws. The commands below compare the saved tables and write a fresh copy separately. Use the input directory option for alternative copies of both CSV files with the same schema.

```sh
python3 -B -m unittest discover -v
python3 run.py --output scratch
python3 run.py --input-dir . --output scratch/repeat
```

Without options the program regenerates results in the results folder. The original three-phase [pilot table](results.csv) remains as a cross-check.

| Output | Meaning |
| --- | --- |
| [Weekly run chart data](results/weekly.csv) | One point per week for completion and time, with audit results where available |
| [Phase scorecard](results/phases.csv) | Ratios of sums, time changes and dual-target decisions |
| [Threshold grid](results/thresholds.csv) | Raw decisions under 12 pairs of completion targets and time allowances per test period |
| [Week omissions](results/omissions.csv) | Omit one baseline or test week, then recompute both measures and the time reference |
| [Audit sensitivity](results/audit_sensitivity.csv) | Reclassify 0–5 filled forms and add 0–1 minute per eligible form in quarter-minute steps. These hypothetical losses replace the audit scenario, never add to it. |

A blank audit field means unmeasured. The calculation uses exact ratios before rounding to six decimal places. Outputs describe a constructed process and require independent review.
