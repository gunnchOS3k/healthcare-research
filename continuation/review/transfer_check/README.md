# Would your answer change?

[Open the offline exercise](index.html) · [Example guide and answers](answers.md) · [Design](design.md) · [Project summaries](summary.csv) · [All matched pairs](pairs.csv)

**Eleven of 115 numerical lessons have a change in the opposite direction under another saved setting.** This observation concerns the switch in each worked example. It does not measure how often a decision will succeed or the chance that one policy is better. The study grids differ and often reuse the same underlying data.

## Start with Jordan’s decision

In [PE-04](index.html#PE-04), two fictional service teams each start at minute zero. Central routing reduces late first responses from three to zero. Would it still help if one team started two hours later? Record a prediction, select a direction, then reveal the comparison. Open the linked original table and check both rows. Keep response separate from resolution.

1. State the unit and what a lower value means here. Subtract the first **outcome** from the second. Keep each scenario's settings together.
2. Explain what changed between the original example and the new one. Select another pair and try again. Search by code or topic. Reset clears the attempt. Buttons work by keyboard.
3. Rebuild both differences on blank paper. Identify a condition that could change the recommendation, the evidence needed to test it and one duty the measure leaves out. Print before revealing the second pair for a practice sheet. Printing after revealing the result includes the arithmetic.
4. For an independent build, use the separate [input-only collection](../../learning/Independent-practice.zip). The viewer contains answers and is for guided practice only. A saved table is an illustration. No individual's performance has been measured.

## What the audit found

| Comparison in original grid | Count | Interpretation |
| --- | ---: | --- |
| Same strict numerical direction as the lesson | 1,134 | Includes the 115 numerical worked examples |
| Opposite numerical direction | 84 | Eleven projects, 50 pairs in PE-01 alone |
| Equal displayed values | 299 | Present in 46 projects, including five with reversals |
| Status on at least one side | 3 | In SC-05 neither option was feasible in those pairs |
| Identical ordered labels to the lesson | 6 | Includes the five categorical worked examples |
| Different ordered labels | 3 | HI-04 varies by form version |

The 1,529 pairs use 3,058 of 4,940 rows. Another 1,848 use levels outside the selected switch. [Thirty-four](unpaired.csv) have no exact counterpart. Five projects have only the anchor pair for this comparison, HQ-01, HQ-04, HI-01, HI-02 and GH-05. A single match cannot test another context. The screen deliberately highlights a reversal before a status, changed label, tie or repeated direction when available. It is unsuitable as a blind assessment.

## Why 34 rows lacked a partner

The [secondary design](unmatched_design.md) was prepared after the first audit. It preserves that result. Three different questions require three analyses.

- **PH-02.** Cross the same nine regional reference choices and three list sizes with both eligibility cutoffs. Reconstructing all 30 old rows and [24 new settings](added.csv) yields [27 comparisons](floor.csv). Raising the minimum from one to 500 households removes 12 eligible areas. All nine ten-site comparisons retain six of the original ten instead of ten. The 20-site lists lose seven or eight relative to their central list. Retention from a reference and direct overlap of two lists are different measures. The regional frame stays fixed. These public aggregates do not establish individual need or selection probabilities. [Data provenance](../../community/README.md)
- **PE-04.** Under the unit rule no one changes desks. The transfer charge cannot affect that baseline. Entry-by-entry checks permit [six additional contrasts](response.csv) using three repeated controls. At opening minute zero, adding 30 minutes per transfer makes central routing one case worse instead of three better. Two previously late responses improve, while three new ones are late. No new observations were collected.
- **HS-04.** At the $750 cap the selected plan is part of the displayed label. A closing time of 20 instead of 21 changes the optimum for both objectives. [Fixing the original set or choosing again](closing.csv) yields the same six new hours at the earlier close. Choosing again drops West and reduces cost by $240. Paying for a partner and adding distinct coverage are separate decisions. Reoptimization is a different comparison from leaving the plan unchanged.

## Reproduce from this directory

Run `python3 -B replay.py`, `python3 -B unmatched.py`, `python3 -B build.py` and `python3 -B -m unittest discover`. These compare files without replacing them. Add `--write` to each of the first three in order only to regenerate. No third-party packages, random input or external requests are needed for these checks. For the optional browser check use `node browser.cjs` with local Playwright and Chrome as in [browser record](../../records/browser.md).

The locked [switches](switches.txt) apply to the 110 bundled labels. An underscore encodes a space. Leading ^ and trailing $ anchor the literal beginning or end. For ten multiple-column keys the changed column must equal the entire anchor level. All remaining text or fields must agree. A reverse substitution must recover the same key. The independent test compares both groups by matching the untouched portions and recomputes signs with fractions. The source hashes agree with the applied receipt directly for 116 tables. Four informatics tables are verified project slices of two joint result files. The initial whole-file check exposed the difference.

Read row numbers with column names on row one. Delta and extrema refer to unrounded subtraction of the *printed* values. A zero does not establish equality at higher precision. Blank differences indicate labels or unavailable results. A literal minus one is handled as missing only where the [status rules](../../learning/codes.py) say so. The summaries count matching label transitions or matching numerical directions under the same column. Unit descriptions refer to the full contrast, with the PH-02 reference size explicitly varying. Exact matching tests printed context, not hidden effect isolation, a causal comparison, a real-world recommendation or independent replication. No baseline result was replaced.
