# G13 • Which proposals can the office start without knowing who will be absent?

Private RA-02 extension, 1 January 2027 UTC. Eight fictional proposals. **A feasible calendar for every future can still leave the office without a workable first move.** Under the main conditions, advance knowledge admits 119 selections. Requiring a single opening admits 114. The leading portfolio survives. No grants, staff performance, probabilities or actual staffing needs are estimated.

Read [the policy holds](routes.md), [evidence appraisal and search](sources.md) and [the timestamped local design](design.md) first. The design and original inputs are covered by [the input list](inputs.sha256) and [timestamp](frozen.txt). This is an exploratory local exercise with known source data. No registration, manuscript or institutional recommendation.

## Review the same decision twice

The office knows its internal budget, monthly coordinator hours, delays to B and C and any conflict preventing Y from reviewing B. After month one it learns if E is delayed and whether X or Y is absent in month two. Exactly one reviewer misses that month. Both return for month three.

1. Fix the same set of proposals across all four futures. The **advance** test allows the opening work and reviewer choices to depend on the future. This is an upper bound on feasible selections.
2. The **common** test fixes one opening in advance. Only the work in months two and three can respond to the new information.
3. Each file gets one qualified reviewer when it starts. A split uses two consecutive months with positive work in each. Every continuation costs an additional h hours in its second month. The last allowed date is a completion deadline. Zero means free handoff. At 100 no continuation fits. The monthly pool cannot borrow time. Rank by priority count, higher nominal award, lower internal cost, then alphabetical order.

### A winner that survives

At $130,000, 84 hours each month, timely B and C and no recusal, both tests choose **BCEG**. It costs $127,000, covers five priorities and carries $770,000 in nominal awards. The common schedule opens C with Y and G with X, using 56 + 26 = 82 hours. Either remaining reviewer can open B in month two for 52 hours. E needs 50 in month three under either readiness date. No handoff required.

| Handoff hours | Advance selections | Common selections | Lost |
|---:|---:|---:|---:|
| 0 | 119 | 114 | 5 |
| 100 | 108 | 107 | 1 |

Counts include the empty portfolio. These are distinct portfolio counts, regardless of how many schedules achieve them. The 96 combinations below are equally enumerated test conditions. They provide no sampling or likelihood interpretation.

### A false assurance, even with a free handoff

Inspect [ACG](results/acg.csv) under those same conditions. It costs $95,000. A needs 54 hours by month one. C requires Y and G requires X, both by month two. Opening A alone leaves two starts competing for a single seat. E's timing is irrelevant here.

* If X will be away, start A and G together for 80 hours. Y can then start C.
* If Y will be away, start A and C instead. After 54 hours on A, 30 remain for C. Carry 26 hours on C into month two and assign G's 26 hours to the calendar with X. This permits at most 84 − 26 − 26 = **32** handoff hours.

Thus 32 passes the advance test and 33 fails it. There is no common opening even at zero. The conflict is visible only when the first decision is held fixed.

### A one-hour reversal

At $130,000, 68 hours monthly, timely B and C, with Y recused from B, find the rows covering 28 and 29 in [the interval table](results/intervals.csv).

| Handoff hours | Advance winner | Common winner | Common count | Common nominal award |
|---:|---|---|---:|---:|
| 28 | BCE | BCE | 76 | $670,000 |
| 29 | BCE | ABE | 70 | $655,000 |

With the conflict, B can use only X and C only Y. Either could lose its sole available reviewer next month, so both must open now. Their 108 hours leave 40 hours of work for month two, exactly 28 hours short of its cap. In ABE, A must finish in month one and B must start then. Their 106 hours leave 38 for month two, accommodating up to 30 handoff hours. E can wait for month three. The $15,000 change is a difference in stated awards, with no evidence about receipts or funding odds.

Across 96 opening conditions the common test excludes at least one advance selection in 60 cases at zero handoff cost and 55 with whole files only. The leading choices differ in 7 and 10 cases respectively. Within the common test, changing from free handoff to whole files changes 34 of 96 winners.

## Files and independent checks

| File | Rows | Interpretation |
|---|---:|---|
| [controls](results/controls.csv) | 5 | Prior checks by source with difference count |
| [comparison](results/comparison.csv) | 192 | Budget, capacity, late B/C, recusal flag and charge first, then matched outcomes at zero or 100 |
| [intervals](results/intervals.csv) | 543 | Inclusive charge through the final column. Covers all 96 × 101 decisions. Endpoint 100 is displayed separately. |
| [limits](results/limits.csv) | 4,704 | 196 subsets affordable at the maximum budget × 24 nonbudget conditions. Last feasible charge for each test. −1 means impossible even at zero. |
| [acg](results/acg.csv) | 48 | Three openings × four futures × four charges |
| [witness](results/witness.csv) | 72 | Six examples × four futures × three months. Reviewer letters pair in order with starts. Prior work and handoff are included in total. |

The generator enumerates start calendars, checks reviewer assignments, uses maximal progress and searches the monotone charge boundary. At most two files can start in month one, each individually smaller than the capacity. Any necessary excess fits in a single eligible continuation if either can continue. Deferring more or creating another handoff cannot help. Month two has at most one new file. The fixed first group therefore has a single sufficient opening allocation and reviewer assignment across later states. This simplification depends on the single pool, fixed due dates and no further reviewer work.

[The independent test](test_reading_g13.py) enumerates positive first-month work allocations, including simultaneous partial starts, and verifies the least remaining work also uses the fewest continuations. It evaluates every possible month-two start and final carry by remaining capacity inequalities, checks all limits, all 9,696 choices and each saved schedule, then rebuilds the six tables byte for byte. An initial disagreement exposed an incorrect manual eligibility entry in the independent test. Source H is eligible for Y alone. Correcting that transcription resolved the mismatch without altering the model or results.

From this directory, with standard Python and the original private tree available, run:

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B inspect_g13.py replay
diff -r results replay
shasum -a 256 -c audit.sha256
```

[Verification log](verification.txt). The checks establish reproducibility on these inputs only. A digest does not validate a staffing model.

## Prior boundaries and remaining decisions

* The [original case](../../../projects/RA-02/README.md) is checked against all 2,246 feasible keys and schedules and 24 calendar counts and winners. The independent [desktop check](../../audit/desktop/README.md) used Calc 26.2.5.2 on disposable copies to verify supplied schedules. It did not optimize selections or run this extension. Native Excel behavior remains open.
* The [staffed-hours extension](../../extensions/ops/design.md) had 18 whole or freely divisible scenarios without reviewer limits. The [earlier review calendar](../grant_calendar/README.md) used whole files with first-month availability stresses. Replay covers its 576 count and choice rows and three commitment classes. Neither supplies evidence of actual handoff costs. Here the absence moves to month two. Only within-row advance and common results isolate opening information.
* [A03](../protected_service/README.md) uses a different weekly service, teaching and research allocation and no shared proposal calendar here. Do not pool their hours, reuse their outcomes or treat the eight repeated proposals as independent validation. Humans must assess overlap, title requirements, authorship and prior dissemination.
* Before operational interpretation, obtain authorized independent evidence on actual file release and deadline definitions, who can review each file, when availability is knowable, continuation work and administrative overhead. Check larger unseen proposal pools, realistic absence patterns and alternative priority rules. No evidence here supports actual staffing, deadline compliance, money earned or a claim of methodological novelty.
