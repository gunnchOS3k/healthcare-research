# The question list stayed the same. The promise changed.

HP-02 · private AI-assisted teaching audit · [Attempt the exercise](practice.md) · [Separate key](answers.md) · [Design](design.md) · [Specialist questions and dated sources](source.md)

**Decision for the fictional review panel.** Retain each version with its exact wording, audience, component, screen, population and supporting records. Inspect changes in meaning and use separately. A question list alone would let a new promise pass unnoticed. The tags in this exercise are invented. No language, product or compliance decision is endorsed.

## Fourteen changes, one field at a time

| What would trigger reinspection? | Formatting triggers out of 4 | Meaning edits missed out of 6 | Transfer edits missed out of 4 |
| --- | ---: | ---: | ---: |
| Different questions | 2 | 4 | 2 |
| Different gaps | 1 | 4 | 2 |
| Any text difference | 4 | 0 | 4 |
| Questions after separating punctuation | 0 | 4 | 2 |
| Normalized words and recorded context | 0 | 0 | 0 |

A period after *exactly* in case c removes a missing accuracy question when splitting only on spaces. In case d the comma drops the same question, but its tag was present and the gap list stays the same. Better token separation fixes these formatting examples. It still misses negation, a switch between detection and prevention, a changed component and a new edition. Comparing exact words alone misses audience transfers.

The final check was built from the same fields deliberately altered in this exercise. Its apparent success is a construction check. **Change the intended population outside those fields and all six checks remain silent.** No independent reviewer, sampling frame, accuracy estimate, legal conclusion or validated screen exists. Archiving context creates review time and version-management costs. Measure staff minutes, disagreements and missed transfers on authorized material before drawing workload conclusions. Missing population or accessibility information may hide which users were never represented.

## Trace and repeat

Open [edits](edits.csv), [before and after](pairs.csv), [flags](changes.csv) and [all counts](summary.csv). Each letter corresponds to one edit of the indicated original row. One denotes a changed signature, zero an unchanged one. The last summary column combines unchanged meaning and transfer cases. A blank attachment is never evidence of an outcome. This test keeps attachments fixed, unlike the [earlier source pooling exercise](../choice_review/README.md).

Run `python3 -B compare.py` then `python3 -B -m unittest discover` here with standard Python. The checks compare all nine original rows, 22 requests and eight missing prompts, verify single changes, reconstruct expected flags and reproduce the saved files. Use `--write` to refresh tables only. The timestamp and source checksums record the design before calculation. Keep a verbatim history. Never normalize away a negative, decimal or other potentially meaningful change in practice.
