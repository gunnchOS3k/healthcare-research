# G16 · Which two requests should get a follow-up review?

**In this fictional batch, prioritizing a visible yes without a name catches two of five unresolved requests. Prioritizing an old directory entry catches one.** The advantage can disappear with one extra minute of reporting delay. A different choice works better when more reviews are available.

This private exercise uses ten fictional requests and nine fictional destinations. It measures whether the office reserves reviews for the right records. It observes no appointments, services, patient outcomes or benefits of intervention. No messages were sent.

## Try the decision

At work minute **120** the office can reserve two end-of-shift reviews. A record needs review if by minute **480**, inclusive, no destination has replied yes with a named accepting desk. The reviewer cannot see future replies. Reserving a place cannot affect routing or create acceptance. The full simulated clock supplies the answer for grading.

Use five backup permits, original owner fields, no stale refresh and ascending numeric ties. At minute 120, only Q1 has a named reply. Q3, Q4 and Q7 have a yes with no owner. Q10 has no send. The remaining five have pending messages. Review [the ten cases under each rule](results/example.csv).

| Priority, then numeric order | Two reserved places | Captured at 480 | Missed | Minimum places to catch all five in this order |
|---|---|---:|---:|---:|
| Numeric order only | Q2, Q3 | 1 | 4 | 9 |
| First destination older than 30 days | Q2, Q4 | 1 | 4 | 7 |
| Latest dispatched request has a visible yes without an owner | Q3, Q4 | 2 | 3 | 9 |

Q2's original destination was stale, but its backup replies with a named owner at 135. Reserving Q2 spends a place on a case that resolves on its own. Q3, Q4 and Q7 lack a named reply in the finite batch. Q5's named reply arrives at 500, after the deadline. Q10 was never dispatched because the backup limit was exhausted. These five failures have different administrative explanations.

At **seven places** the stale rule reaches all five, whereas the handoff rule reaches four. Q10 comes earlier under the stale rule. No single ordering dominates. A review missed here means only that the office did not reserve a place. Nothing was changed in the original queue.

## Separate the directory problem from the handoff

Keep the same five permits and allow 20 minutes to check the old D entry. Compare successful versus failed refresh with equal **review** effort. Actual downstream dispatch work can differ. E's owner is a distinct hypothetical change inherited from the previous exercise. Zero reporting delay, two places.

| D check | E has named role | Still open at 480 | Stale priority captures | Handoff priority captures |
|---|---|---:|---:|---:|
| Fails | No | 5 | 1 | 2 |
| Succeeds | No | 4 | 1 | 2 |
| Fails | Yes | 2 | 1 | 1 |
| Succeeds | Yes | 2 | 1 | 0 |

Successful D verification with no E role allows Q4 to obtain an owner at 140. The handoff list then correctly reserves Q3 and Q7. With E assigned too, only Q5 and Q10 remain open. No ownerless yes is visible, so the handoff rule defaults to Q2 and Q4. Both receive a named reply by the deadline. The stale list includes Q10. A smaller backlog can make the original prioritization less useful.

### The one-minute boundary

Hold D successfully refreshed, E blank and all other conditions fixed. The reviewer's display gets replies later than the operational queue. A reply is visible when its arrival plus the reporting lag is at most 120.

| Display lag | What the reviewer sees | Handoff list | Captured of four |
|---:|---|---|---:|
| 5 minutes | Q7 reply at 115 appears exactly at 120 | Q3, Q7 | 2 |
| 6 minutes | Q7 appears at 121, outside the decision | Q3, Q2 | 1 |
| 46 minutes | Q3 at 75 is also invisible | Q1, Q2 | 0 |

The stale rule still catches one in all three conditions. The underlying four misses are identical. A useful validation exercise would distinguish actual event times from screen posting times before trusting a priority list. No waiting threshold for real services follows.

Across the matched zero-lag two-place settings with E blank, the handoff rule beats, ties and loses to the stale rule in 30, 48 and 2 cases. With E assigned the corresponding counts are 0, 60 and 20. Each group of 80 represents 40 simulations with two review tie directions on the same ten requests. These are design contrasts, without prevalence or probability weights.

## Evidence and reproduction

[Live publisher and venue checks](routes.md) preceded this work. [Sources, exact locators and searches](sources.md) distinguish discharge, report receipt, attendance and named acceptance. The Ontario lead's 55.8% connection figure is compatible with 24 of 43 under ordinary rounding. No integer count over 35 discharged people produces 55.8%. The article also considers people under review for discharge. A direct attribution to the discharged group would be unwarranted.

The [local design](design.md), [input hashes](inputs.sha256) and [time](frozen.txt) precede the main analysis. This was an exploratory replay of known cases. The [practice audit](practice_check.md) is a later separate check. Run in this directory with standard Python and the original private tree available.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c practice_inputs.sha256
python3 -B -m unittest discover -v
python3 -B run_g16.py replay
diff -r results replay
shasum -a 256 -c audit.sha256
```

| Table | Reading it |
|---|---|
| [Historical checks](results/controls.csv) | Six original summaries, lab copy, 60 traces, 80 later batches, 640 sends and 160 cutoff records matched. |
| [Decision comparison](results/comparison.csv) | 480 two-slot rows keyed by review, E_owner, backup_limit, order, tie and rule. Order controls dispatch. Tie controls review order. No lag. |
| [Reporting stress](results/stress.csv) | Same 480 keys. First lag changing captures from zero-lag count, extrema and places needed to cover all misses under the worst display lag. |
| [Intervals](results/intervals.csv) | 1,644 rows. Same keys plus lag. Through is inclusive. Eleven space-separated capture counts correspond to 0 through 10 places. Adjacent rows may have the same list despite changed visibility. |
| [Example](results/example.csv) | Ten cases per rule. Keep the final columns hidden when practicing. |
| [Cohort](results/cohort.csv) and [practice](results/practice.csv) | External arithmetic only. No local parameter transfer. |

Captured means listed and still open. Missed means still open and omitted. The column `reserved_on_named` counts reservations spent on requests that have named owners by the deadline. Hindsight maximum assumes perfect knowledge and only benchmarks the decision. A blank or late name cannot establish that no work occurred.

[Code](run_g16.py) ranks only information visible at the decision. [Independent tests](test_reading_g16.py) use the archived outcomes directly and reconstruct selections across 80 batches, two tie directions, three rules, 121 integer delays and 11 capacities. They remove all hidden reply contents, test the exact cutoff and reproduce result bytes in a temporary directory. [Verification record](verification.txt). Checks do not establish external validity.

**Remaining work.** The [prior test](../directory_referral/README.md) changed routing and bounded possible completion. This exercise leaves that queue unchanged. [D03](../reading_d03/README.md) examines information and offers, with no record linkage. Do not pool either with these ten requests. Human review must verify authorized clock definitions, disposition accuracy, locations of ordinary follow-up work, urgency and fairness constraints, staff effort, true service evidence, tool history and authorship. An independent population and prospective evaluation would be needed to test actual effects.
