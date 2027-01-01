# B02 • Which amendment belonged to an earlier export?

**Knowing the amendment order resolves only 126 of 504 histories when the log gives coarse times. Knowing which changes were effective by export resolves 384. Together they resolve all 504.** These are exhaustive alternatives for one fictional clock, not measured frequencies.

Private HI-05 technical exercise • 1 January 2027 UTC. [Publisher and HL7 checks](sources.md) · [Initial design](design.md) · [Follow-up design](followup.md) · [Learner problem and answer](practice.md)

## What changed?

The [earlier source check](../reading_b02/README.md) tested complete snapshots versus mixing versions and highlighted missing export evidence. The [HI-02 dashboard](../revisions/README.md) instead scored delays and stale deliveries against numbered issues. Here all HI-05 snapshots are present at review, with no delivery failure. The missing evidence is **which one was in force** when an older export was produced. Motion windows never move.

Reconstruct both layouts using the [original 12 windows](../../../projects/HI-05/windows.csv) and [prior changed fields](../reading_b02/results/substitutions.csv). The [controls](results/controls.csv) reconcile 18 motion projections and 80 prior version comparisons. Historical decimal displays use half-even rounding, including 11.525 to 11.52. A and B are paired checks on the same data. No new receiver or profile was run. Preserve the [original local profile](../../informatics/protocol.md), [modifier check](../exchange/README.md), [guard](../guard12/README.md) and [reader study](../receiver_trial/README.md).

For this exercise alone assume four complete source editions were authorized independently. Each new edition replaces all prior rows. Differences occur only at minute 2. The earlier substitutions remain test changes.

| Edition | Opaque label | Received packets | Mean speed in degrees per second |
|---|---|---:|---:|
| Base | R4 | 59 | 14.2 |
| Count | K3 | 58 | 14.2 |
| Loss | A8 | 0 | Unknown |
| Speed | Z1 | 59 | 14.3 |

Base starts at tick 0. Give the three amendments different effective ticks from 1 through 9. The export takes the last edition effective **through tick 5 inclusive**. Thus there are 9 × 8 × 7 = 504 complete histories. An auditor sees the entire catalog after tick 9. The exported record itself cannot supply evidence of its own authority.

## What if the log is imprecise?

The log groups amendment ticks into 1–3, 4–6 and 7–9. Add exact relative order, three cutoff flags, both or an independent export reference. Group all histories giving identical evidence. Only compare against their possible complete versions. A return matching all possibilities agrees, one matching none differs and a partial match remains on hold. An inconsistent reference or missing catalog edition invalidates this comparison. A fully verified export reference is an idealized control.

| Evidence | Correct unique edition | Wrong forced choice | Unresolved histories | Held returns out of 2,520 |
|---|---:|---:|---:|---:|
| Opaque labels alone | 0 | 0 | 504 | 2,016 |
| Buckets | 60 | 0 | 444 | 954 |
| Buckets and relative order | 126 | 0 | 378 | 756 |
| Buckets and cutoff flags | 384 | 0 | 120 | 246 |
| Buckets, order and flags | 504 | 0 | 0 | 0 |
| Exact effective ticks | 504 | 0 | 0 | 0 |
| Buckets and verified reference | 504 | 0 | 0 | 0 |
| Force largest label | 160 | 344 | 0 | 0 |
| Force latest eligible bucket start, then largest label | 325 | 179 | 0 | 0 |

For each history test the four catalog returns plus a combination of 58 packets and 14.3. The combination is ruled out even when every edition is possible. Every forced wrong selection both accepts one wrong return and rejects the one right return. For buckets alone the 954 holds include 444 faithful returns and 510 other candidates. Eighteen ambiguous histories still identify the minute-2 count, and eighteen identify speed. Identifying a field does not identify the export. Rearranging arbitrary edition labels can reduce the largest-label shortcut's correct count to 24.

[Summary and denominators](results/summary.csv) · [Evidence groups](results/patterns.csv). The digits after b name the buckets for count, loss and speed in that order. In o312 the speed edition (3) precedes count (1) and loss (2). In f101 only count and speed were effective by tick 5. The actual column lists possible authorities. Compared records the editions used by the rule.

## How many independent facts are missing?

A [second calculation](facts.csv) asks about six possible facts, one cutoff flag per edition and one ordering comparison per pair. Starting with buckets alone, 60 histories need no questions. The smallest worst depth of their visible log is one question for 270 histories, two for 168 and three for six. Counting the actual branches taken gives **586 questions** across the exhaustive histories versus **738** for the smallest fixed question set per log. The 152-question difference depends on the stated tie rule. No estimate of staff time or average-optimal policy follows.

The calculation stops when all compatible histories give one edition. Otherwise try every fact splitting the histories, add one to the larger remaining branch depth and take the smallest result. The fixed comparison checks every subset of the six facts. The [tests](checks.txt) independently reconstruct log partitions and decisions, verify depth feasibility and impossibility one level below, exercise boundaries, permute labels and regenerate every table.

## Limits and offline checks

Coarse effective times, unique ticks, complete replacements, trustworthy adjudication and exactly three changes are assumptions. This clock sits outside the message. Bundle assembly, resource update, activity recording, source approval and export times have distinct meanings. No real services, people, contacts, approval procedures, source authenticity, clinical meaning, standards conformance or receiver performance are tested. A future authorized review would need independently recorded export references, rules for simultaneous amendments, clock accuracy, corrections, incomplete histories and scope.

Use standard Python from this folder with fresh local names.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c addendum.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest discover -v
python3 -B audit.py fresh
diff -r results fresh
python3 -B questions.py fresh.csv
cmp facts.csv fresh.csv
```
