# Twenty-one independent comparisons

Open the [private workshop shelf](../workshops/index.html) to select an exercise by ID or topic. Every archive here includes START.md, a case-specific seven-stage lesson, rules, source data and a file manifest. The practice copies omit solution code, computed tables and instructor keys. One exception to the raw-source convention is the Source exercise. Its input is a set of masked receiver observations for reconciliation, not the outcome of the comparison. Raw wire decoding remains a separate check outside that assignment.

## What to do after an attempt

Use [the scoring guide](../workshops/rubric.md). For each case, open the named follow-up in the [study room](../../labs/index.html) only after saving your answer. Select the two guided settings, compare units, inspect exact rows in the downloadable table and consult the key. The practice archive can support multiple questions.

| Packet | What an instructor can independently check |
|---|---|
| [Inspections](checklist.zip) | The sample-size boundary from the follow-up form count alone. Estimate baseline time from weeks 1–4 and sample only weeks 13–16. |
| [Coverage](workforce.zip) and [Exits](linkage.zip) | The EH vacancy ledger through last hire and the attainable lower bounds at consecutive exit counts. |
| [Contracts](thresholds.zip) and [Payroll](realization.zip) | Opportunity loss at the two budget levels and discounted cash from whole blocks of eligible payroll. |
| [Opening](validation.zip) and [Reserves](shift_budget.zip) | Paired intake schedules on 900 new streams and staffing eligibility before later evaluation. |
| [Relief](capacity.zip), [Offset](desk_window.zip) and [Reserve, Overlap and Reuse](ward_chain.zip) | Minute-level occupancy, group wait conservation, interruptible availability and paid-day boundaries. |
| [Source](source_match.zip) and [Edition](revisions.zip) | Actual mismatched coordinates in two labeled-by-number samples and a rollback after a late repeat. |
| [Motion and Messages](signal_gaps.zip) | Every contiguous pulse gap and all pairs of removed positions per device-minute. |
| [Interruptions](workflow_timing.zip), [Rosters](relief_roster.zip), [Suppliers](supply_joint.zip), [Overflow](overflow.zip) and [Grants](grant_calendar.zip) | Independent queue, roster, random-stream, transfer and scheduling calculations from the extracted package members. |

## Maintenance

Run python3 -B -m unittest discover -v here. The tests check the exact packets and selected calculations across all 21 lessons, including independent reconstruction of both endpoints or the change. They do not validate every auxiliary analysis. The responses stored as observations.json regenerate using the earlier local receiver, documented dependencies and the fixed ordering in evidence_input.py. Generate fresh archives only after reviewing user changes. Use python3 -B build.py --write to refresh the 18 derived archives. Check the main study and source evidence separately. Human execution, practical validation and professional assessment remain open.
