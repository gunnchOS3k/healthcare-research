# G19 • What does the operator know after an interrupted save?

Private evidence review v1, 1 January 2027 UTC. [Try the offline correction](index.html) · [Seven stages](learn.md) · [Answer key](answers.md) · [Route checks](routes.md) · [Primary evidence](sources.md) · [Pre-run design](design.md)

**Keep the saved state and tray value inspectable through the remaining route. Make undo reachable there too.** In the fictional text-to-voice switch, only that combination handles all four hidden cases within six actions while protecting a correct save. A five-action limit leaves the incorrect saved entry unresolved. This is a design decision for the next prototype, with no measured human outcome or claim of accessibility compliance.

## Change one thing at a time

An earlier checkpoint restored text access to edit a destination. A second interruption erased the receipt. The intended tray is Gold. The value might be Gold or Blue, pending or already saved. A receipt is truthful if accessible. Inspection counts once. The operator must leave exactly one correct live entry and acknowledge it without reversing an already correct save. Every necessary operation must be allowed in all still indistinguishable cases.

[Choices](results/choices.csv) starts with the six controls. Line numbers count the header. Each count is out of four possibilities. The table starts with voice access, inspection and undo through either route, both fields visible, protected correct saves and six actions. The last line explicitly changes the protection rule from the state-only row.

| Line | Change | Finished | Incorrect save still live | Correct save reopened | Longest finished path |
| ---: | --- | ---: | ---: | ---: | ---: |
| 215 | Reference | 4 | 0 | 0 | 6 |
| 214 | Limit of five actions | 3 | 1 | 0 | 5 |
| 211 | Text-only undo | 3 | 1 | 0 | 5 |
| 179 | Text-only inspection | 0 | 1 | 0 | — |
| 191 | Value alone | 0 | 1 | 0 | — |
| 203 | Saved state alone | 2 | 1 | 0 | 5 |
| 205 | From line 203, allow a correct save to be reopened | 4 | 0 | 1 | 6 |

**Why the gap survives.** Seeing Gold alone cannot distinguish a draft needing review from a save needing Finish. Guessing may duplicate a save. Knowing draft status alone allows setting Gold before review for either initial value. Knowing only that a save exists leaves a choice between confirming an error and undoing a correct entry. Holding after inspection avoids either new action but leaves any existing mistake in place. The relaxation on line 205 hides that tradeoff if only completions are counted. Undo can change the live state. Any exposure before reversal remains possible.

[All 1,152 traces](results/traces.csv) expand 288 settings. The [solver](audit.py) searches every legal common command at each observation, accounting for all possible responses and minimizing worst actions. Undo returns the draft without extra information. Review reveals its value. Set Gold resets review. A zero in solved means there was no guaranteed completion within the budget under the specified command rules. The worst length excludes holds and is blank if nothing finishes. Held cases show zero actions when unavailable and one when inspection alone revealed the impasse. Customers, rates, time distributions and a statistical sample are absent.

## What was verified

* The original [EX-03 exercise](../../ergonomics/EX-03/challenge.md) assumed successful corrections. Recalculation from the [2,400 fictional entries](../../ergonomics/EX-03/inputs/entries.csv) matched 36 summaries and 21,600 item rows. The [control report](results/controls.csv) also verifies all 144 prior interruption settings through the complete field and all 96 worked event rows. In the full-uptake 20-second text checkpoint case, 214 outages leave 2,186 automated entries with 421 mismatches and [84 every-fifth triggers](results/triggers.csv), starting at month 1 entry 16. These are possible starting locations only. The four toy states have no observed mapping or incidence.
* [F02](../reading_f02/README.md) shows a 467-second fee cushion in the uninterrupted scenario and 2,108 extra seconds under the earlier interruption case. No seconds per command or labor effects can be inferred here. [The clinical lead](sources.md) has a 26/30 usability result, distinct from 31 participants. [VoiceAlign calculations](published.csv) reproduce a 25.41% change in mean commands and a 13.20 percentage point change in failures. Neither endpoint establishes protected recovery.
* [Seven tests](tests.txt) include a closed-form solution for every setting, independent event replay, equal visible histories, original trigger keys, published arithmetic and byte regeneration. The separate [browser check](browser.cjs) passed at 1,366, 390 and 320 pixels, with 200% root text size for the last trace sweep. Each width checked 288 protected six-action traces and 465 commands. Matching post-inspection observations, horizontal page fit, keyboard completion, reset and Stop passed with no reported page errors or external requests. Buttons simulate route availability. No speech engine, screen reader, actual users or ability to recover a real record were evaluated.

## Recheck locally

Run from this folder in the retained private tree. Standard Python is sufficient for the numerical audit. Rebuilding replaces only the derived CSVs here. Tests build temporary copies. A browser rerun separately requires the existing local Playwright module on NODE_PATH and Google Chrome for macOS. Set CHECK_DIR to a private temporary folder if using the shared check convention. The checker saves no files.

~~~sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c aggregate.sha256
python3 -B audit.py
python3 -B aggregates.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
node browser.cjs
~~~

**Before relying on this result.** An actual system might permit a harmless repeated save, stale receipt, failed undo, further interruption or a read-only review across both states. Any can change the action sets. Determine realistic commands, review ownership, time limits, assistive input and output, repeated interruptions, residual harm and escalation procedures with authorized human review. Review WCAG applicability, real-device focus and announcements, privacy and source rights. Preregister task sampling, failures, subgroup support and uncertainty before any approved evaluation. The model has no human validation, novel publication claim or release authorization.
