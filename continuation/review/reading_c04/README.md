# C04 • When should a gesture ask for confirmation?

Private engineering audit, 1 January 2027 UTC · [Practice kit](results/Practice.zip) · [Seven stages](learn.md) · [Key](answers.md) · [Design](design.md) · [Source review](sources.md) · [Publication holds](routes.md)

**A separate confirmation can reduce automatic errors while creating many opportunities for accidental approval.** At the primary setting the tested lookup made zero unintended automatic executions. In the smaller-amplitude scripts, matching the prior rule would still require at least 19 of 27 intended prompts to succeed while no more than seven of 40 idle prompts were approved. No response to any prompt was observed. Keep a separately reachable non-gesture route and cancellation in any future prototype. Do not interpret this test as validation of an assistive device.

## What changes when the range is smaller?

[Transfer table](results/transfer.csv), lines 26–33. Threshold 0.45, deadline 500 ms from the first high, 60 intended and 60 idle scripts per amplitude group. Each script contributes once as a test case. The earlier either5 control executes after five initial highs or a second rise following at least two lows. The support1 rule requires at least one training command and no training idle occurrence for an automatic execution. Seen idle-only patterns are suppressed. Other detected patterns request confirmation. Empty patterns are always suppressed.

| Range and rule | Automatic intended / idle | Prompts intended / idle | Misses if nobody responds | Misses with ideal responses | Minimum intended approvals / maximum idle approvals to match control |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full, either5 | 49 / 6 | 0 / 0 | 11 | 11 | No prompts |
| Full, support1 | 32 / 0 | 27 / 39 | 28 | 1 | 17 / 6 |
| Smaller, either5 | 45 / 7 | 0 / 0 | 15 | 15 | No prompts |
| Smaller, support1 | 26 / 0 | 27 / 40 | 34 | 7 | 19 / 7 |
| Smaller, support3 | 22 / 0 | 31 / 40 | 38 | 7 | 23 / 7 |
| Smaller, ask on detection | 0 / 0 | 57 / 60 | 60 | 3 | 45 / 7 |

Ideal responses assume every intended prompt is confirmed and every idle prompt dismissed. The two limits in the last column apply simultaneously and separately by group. The additional support requirement costs four automatic successes in the smaller group while leaving its idle prompts unchanged. The signal stage takes 500 ms from detection for support1, versus 418.42 ms averaged over all 57 detected smaller intended scripts under either5. This includes expired attempts. It differs from the [historical](../movement_tasks/README.md) successful-only latency measured from index five. Response time, physical effort, preference and fatigue are unobserved.

**A failure a perfect prompt cannot fix.** At 0.75 and 350 ms, held-out idle trace T056 has the same relative high/low pattern as one training command and no training idle case. Support1 executes it, exceeding the control's zero idle allowance in the full group. No response on other prompts can undo that automatic event. Separately, no smaller intended trace reaches 0.75. At that threshold merely matching the smaller group's zero detected successes leaves 60 misses. Require an absolute access target before any use. Inspect [individual decisions](results/decisions.csv) and [pooled counts](results/codes.csv). The codes file pools both halves for the descriptive bound. Fold-specific counts are in decisions.csv.

## What the signal alone cannot decide

Each original script covers 40 samples at 50 ms. After the first threshold crossing take eleven binary readings through the 500 ms deadline. The [decision module](policy.py) sees only that relative pattern and pooled training frequencies. A preexisting [opaque mapping](../movement_tasks/scoring_key.csv) divides odd and even trace numbers for cross-testing. The detector cannot use amplitude group, exact amplitude, trace name or absolute onset. The earlier generator and results were known, so this split tests transfer across scripts only.

* Of 120 intended and 120 idle scripts, three intended never open an attempt. Among 19 nonempty patterns, five occur under both labels. They contain 52 intended and 114 idle windows. A deterministic rule making no idle executions can automatically execute at most **65 of 120** intended commands. Even allowing false activations, minimizing the sum of misses and idle executions by class leaves at least **24 errors**. These bounds assume full knowledge of the fixture. Support1 instead uses the other half's labels.
* [Representation check](results/bounds.csv). Adding the absolute index of first detection appears to increase the zero-idle ceiling from 65 to 90. The [generator](../../movement/generate.py) sets intended onset at index five, while idle timing varies. It also changes intended amplitude by range without scaling idle peaks in the same way. Do not use these shortcuts to identify people or infer capability. Extending to 700 ms at 0.45 alone leaves the same ceiling and mixed-group count.
* To recover **all 117 detected intended attempts** with no mistakes, even an ideal independent confirmation would need to resolve every mixed pattern occurrence, 166 prompts. This differs from the smaller target of matching the prior control's 49 full and 45 smaller successes.

## How much can nonresponse change the request count?

After inspecting those bounds, the [separate request check](request_design.md) fixed the control targets in both ranges, zero unintended executions and no erroneous affirmative responses. Each of the five mixed pattern groups must be prompted or suppressed as a whole. Exhaustively comparing 32 subsets gives [these retrospective lower bounds](results/requests.csv).

| Unanswered intended requests allowed per group | Fewest requests | Of these, idle |
| ---: | ---: | ---: |
| 0–4 | 45 | 7 |
| 5 | 81 | 39 |
| 6–8 | 98 | 51 |
| 9 | 130 | 82 |
| 10–11 | 134 | 83 |
| 12–15 | Infeasible | — |

The jump from four to five comes from an indivisible group with 4 intended and 32 idle occurrences. Its one full-range intended case raises the protected full count to the target. A different indicator or a non-gesture route could change this result. No human is presumed to approve correctly, and no number of ideal requests repairs an already executed mistake. This optimization uses the full answer key and cannot justify deployment.

## Recheck and limits

[Original control checks](results/controls.csv) reconcile 12 summaries and 1,440 historical trigger records and 60 summaries and 7,200 previously bounded attempts. [Eight tests](tests.txt) independently tally original sample patterns, opposite-half support and the response bounds, optimize automatic errors and request counts by separate dynamic programs, verify the public field-rate arithmetic and regenerate all output bytes. The kit contains only fictional signals and instructions. Keep [scoring](results/scoring.csv) separate.

From this folder use standard Python with the original private tree. Test discovery builds temporary outputs. The two scripts rebuild the derived results here. The request check verifies the frozen primary tables first.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py
shasum -a 256 -c request_inputs.sha256
python3 -B requests_bound.py
python3 -B -m unittest discover -v
shasum -a 256 -c checks.sha256
~~~

The [primary studies](sources.md) already demonstrate staged recognition and field false-trigger testing. The public tapping count and hourly rate need reconciliation. The historical conference is excluded from journal counts. No manuscript work. The [existing prototype](../movement_tasks/prototype.html) remains separate. This analysis concerns intent ambiguity at command entry, separate from D04 fields and booking validation, C05 activity counts and G19 interrupted saves. There were no actual commands, users, empirical exposure times, health outcomes or accessibility tests.
