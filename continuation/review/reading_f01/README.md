# Which clock does the report use?

**DH-01 and F01 • private administrative exercise.** Compare the [original schedules](../workflow_timing/README.md), [real study denominators](sources.md), [pre-run timing rules](design.md) and [journal holds](routes.md). No patient or live device data.

With one minute of transfer time, the dashboard starting at receipt shows no late items in either historical schedule. The source clock shows 312 late items with one-minute reviews and 320 with two-minute reviews. The difference is in when time starts. Preserve the expected endpoint, batch close, receipt and completion before evaluating timeliness.

## Reconstruct one comparison

The one-hour exercise has 60 expected minute endpoints. Six are missing and six have insufficient coverage. Keep all 12 on hold. Shift their pattern through each of 60 possible positions and evaluate every shift by the same rules. Each comparison therefore has 720 held items across reused patterns. No sampling probabilities are attached. The 180-second hold deadline and 360-second competing task deadlines are illustrative. Each review takes 15 seconds plus five per expected minute and 25 per held item. Ten 120-second assignments arrive six minutes apart beginning at minute six. The clerk works alone, with 3,600 active seconds and a final completion deadline at 3,960 seconds.

| Fixed transfer delay | One minute, arrival order | Two minutes, review priority | Two minutes, five-second lookahead |
|---|---:|---:|---:|
| 1 second | 60 | 60 | 60 |
| 15 seconds | 60 | 60 | 50 |
| 30 seconds | 60 | 20 | 30 |
| 60 seconds | 0 | 0 | 0 |

Cells count phases passing **all** conditions on the true clock. See [all 363 delay comparisons](delays.csv), [six detailed delay settings](phases.csv) and [first failures](examples.csv). For the one-minute policy a tie favors the competing task. For paired reviews the assignment can pause after 30 seconds and costs five seconds to resume. Waiting for a known imminent review adds up to five idle seconds per decision in the third column.

- For ordinary paired review, every phase passes through 20 seconds of transfer delay. At 21 seconds only 30 pass. All 54 late items disappear if the clock starts at batch close, even before considering transfer. At 60 seconds all 320 late items are hidden by starting at batch close.
- For one-minute review, every phase passes through 30 seconds. At 31 seconds only ten pass. Here batch close and endpoint coincide. Starting at receipt conceals 100 late items at 31 seconds and 312 at 60.
- For lookahead, every phase passes through ten seconds. At 11 seconds, 18 competing assignments are late across ten phases. All phases pass again from 16 through 25 seconds. A final passing point is a poor guarantee for shorter delays. The clerk needs a reliable delivery forecast even to use this rule.

For this constrained exercise, the one-minute rule has the longest continuous range if the committee requires every phase to pass. It also uses 2,700 active seconds, versus at most 2,320 for ordinary paired review at a 15-second transfer. This choice changes both batching and priority. It cannot attribute the difference to batching alone. Do not use these thresholds in actual care.

## Check the logic

A first held minute in a two-minute batch can wait 60 seconds for the batch, another 60 in transit and then 75 seconds of work for a two-hold review with no queue. The source clock records 195 seconds, the batch clock 135 and the receipt clock 75. Only the first exceeds 180. Ask a reviewer to explain how the contribution of time origin changes in a one-minute batch.

Run `python3 -B -m unittest discover -v` from this directory. The tests reconstruct 120 historical rows, replay all 21,780 policy, delay and phase combinations with an independent dispatch implementation, and validate source arithmetic. Run `python3 -B arrivals.py` to check or create the three outputs. For all delay rows, true late equals hidden by grouping plus hidden by receipt after grouping plus still late at receipt. Counts of late items, late assignments and passing phases use different denominators.
