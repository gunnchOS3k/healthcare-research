# Did the form recognize the correction?

[Original practice page](../navigation_checks/results/booking.html) · [Revised practice page](booking.html) · [Verification table](results.csv) · [Design](design.md) · [Evidence](sources.md) · [Publication holds](routes.md)

**Every scripted booking finished, but the original page still described a corrected choice as missing.** On each of 32 paths the prior location retained its invalid attribute and old error text until the next action. On the same paths a selected time still carried the instruction to make the missing choice. The revised copy removed the obsolete messages immediately. Neither version sends a request.

| Observation after correction | Original | Revised |
|---|---:|---:|
| Invalid marker on a valid location | 32 of 32 | 0 of 32 |
| Location error still displayed | 32 of 32 | 0 of 32 |
| Time error still displayed after selection | 32 of 32 | 0 of 32 |
| Final practice result matches the selected time | 32 of 32 | 32 of 32 |
| Valid, blank, then valid again leaves consistent final state | 0 of 4 | 4 of 4 |

These denominators refer to deterministic software tests. They provide no estimate of human success or what a screen reader would announce. The 32 paths combine two initial times, keeping or changing the choice, keyboard or button clicks with native list selection, and four layouts. Use the revised copy to practice. Keep the original version to reproduce the discrepancy.

## Independent exercise

1. Draw four states for location and time. Predict the state before submission, after rejection, immediately after correction and after moving to the next panel.
2. Open the original and press Tab, Enter, Tab to reach the location. Leave it blank. Tab to the schedule and press Enter. Check the visible message and where focus returns.
3. Choose the practice location. **Pause before opening the schedule.** Copy only what the page says. Open the schedule, skip the time and attempt to review.
4. Choose one time. Pause before Review. Change the time during review, finish and reset. Count wrong messages separately from unsuccessful completions.
5. Repeat on the revised page. After an error, choose a location, clear it and then choose it again. Check that an untouched reset does not start as invalid.
6. Reconstruct the table independently from [recorded browser observations](browser.json). The fields fixed and timeFixed are the two pauses. Count toggle separately. The top table is the instructor check. A missing marker is represented by null.
7. Defend the change. A colleague says all paths completed so the two versions are equivalent. Give the counterexample, explain why it might matter and identify a question only a participant could answer. An adequate answer distinguishes a stale instruction from an observed user failure and asks whether the change is understandable and announced at the right moment.

## Verification and limits

Run `python3 -B -m unittest discover -v` here. It independently reconstructs all 48 repair orders from [the original steps](../../navigation/PH-05/inputs/steps.csv), checks every observation and verifies exact prototype and table reproduction. The fastest four-route sum remains 23 route-hours. No new repair times are invented. Run `python3 -B repair.py` in a copy to rebuild the alternate page. Run `node browser.cjs` with Playwright and the local Chrome installation to replay against the stored observations. To record an independent run in a copy without browser.json, add `--record`. The recorder refuses to replace existing evidence. Run `python3 -B evidence.py` to verify or create the summary there.

Chrome 159.0.8154.113 was run offline on macOS at widths 1366, 390, 320 and 320 with doubled root text. The initial toggle test assumed Home would return the native list to its blank entry. The value stayed selected on this browser. For the separate four toggle checks per version, explicit selection replaced that keystroke. The 16 keyboard-only task paths per version retain their keyboard controls. The pointer paths include programmatic list selection and pointer clicks. Focus, accessible names of key controls, missing-choice errors, checked radio, final result, reset, horizontal document overflow and unexpected requests were checked. Full observation replay matched on a subsequent run.

No assistive device, OS-level speech feedback, real booking, usability timing, rights determination, representative participation or compliance certification is implied. Confirm announcement quality, cognition, focus visibility and alternative input support with appropriate permissions before any deployment claim.
