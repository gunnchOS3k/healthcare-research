# Which waiting minutes can be counted once?

**Use one ward result for the combined decision.** The three teaching exercises form a sequence of changes to the same schedule. Their headline numbers mix two clocks. After matching the wait measure and the reference schedule, the three steps reconcile exactly. Three stand-alone savings do not. Keep all four research candidates on hold for human review.

Private technical audit, 1 January 2027 UTC. [Scope and definitions](design.md) · [Journal and authorship checks](routes.md) · [Input hashes](inputs.sha256) · [Local freeze time](frozen.txt)

## Trace the records

The [decision cases](../decisions/cases.csv) assign HA-03 to A02, G05 and G18. G02 has HA-04 and FS-02. Each of the three G02 pairs has zero project IDs in common. Removing common IDs therefore leaves the same [ward comparison](../ward_chain/results/comparison.csv) on both sides. Physical line 1 contains the header. **Line 294 is literally the same schedule** across the candidate boundary. Line 295 is shared within G02. None of the three G02 pairs repeats an identical directed comparison. All use just four distinct lines in the linked example, and a single HA-03 contrast recurs in all three comparisons with G02. See [exact record and file identities](results/pairs.csv) and [signed source values](results/links.csv).

For nine early requests, four late requests, standard shifts and 300 m travel, R protects two vacancies, D halves two concurrent discharge tasks and C reduces cleaning from 45 to 30 minutes. Only the initial eight occupants receive D and C. Positive savings mean less total waiting from arrival through placement.

| Change in exercise order | Physical lines | Reported change, after minus before | Request wait before → after | Wait saved |
|---|---:|---|---:|---:|
| HA-03 · R | 290 → 294 | +2,565 wait minutes | 1,365 → 3,930 | −2,565 |
| HA-04 · D after R | 294 → 295 | +230 minutes of departure advance | 3,930 → 3,748 | 182 |
| FS-02 · C after R and D | 295 → 297 | −922 wait minutes | 3,748 → 2,826 | 922 |

Use raw wait totals. The source's wait_saved_min resets to zero at 294 because its comparator keeps the reserve rule fixed. Across the four rows, −2,565 + 182 + 922 = **−1,461 minutes saved**, an increase of 1,461. The 230-minute advance comes from 335 task minutes removed less 105 minutes formerly overlapping. Counting 230 as reduced waiting would overstate the benefit by 48 minutes. The 230-minute increase in late-group waiting between 290 and 297 happens to have the same magnitude as this departure advance. These refer to different events and denominators.

## What changes when the reference stays fixed?

Compare every change separately to line 290. R alone saves −2,565 minutes, D saves 82 and C saves 105. Adding these gives −2,378, which overstates the increase in waiting by **917 minutes**. The pair terms RD, RC and DC are +100, +730 and +23. The remaining three-way term is +64. Together they account for the entire gap. As a cross-check, the [earlier timing experiment](../ward_chain/README.md) gives a D by C interaction of 87 under protection, exactly 23 + 64. Its 1,104-minute benefit from line 294 to 297 is already in 182 + 922.

Across all six introduction orders the R allocation varies from −2,565 to −1,671, D from 82 to 269 and C from 105 to 922. The equal-order allocations are −6386/3, 989/6 and 3017/6 minutes, respectively. They sum to −1,461. These fractions are an optional way to apportion joint change. The data do not identify a uniquely correct split. The orders compare subsets of fixed policies, without simulating a phased rollout.

Across the 68 designed blocks the joint change increased total waiting in 64 and left it unchanged in four, all with zero early requests. The joint saving exceeded the sum of separate savings in 56, fell below it in eight and matched in four. The gap ranged from −1,970 to +1,522 minutes. No individual change had both strictly positive and strictly negative total wait contributions across orders within any one block. The three-way term was positive in 55, negative in six and zero in seven.

The groups tell a different story. In 15 blocks early and late waiting changed in opposite directions. For the late group the additive shortcut gave the wrong sign in five blocks. At 11 early requests, standard shifts and 900 m travel it predicts 938 minutes saved. Late waiting actually rises from 1,189 to 1,575, a **386-minute increase**. Four late requests are included in every block. Never add the after-midnight subset to total waiting or count unresolved requests at midnight as another time saving.

- [Effects](results/effects.csv) contains five outcomes per block. Base and final are raw levels. R, D and C are separate savings. Two-letter columns are excess savings beyond singles. RDC is the three-way excess after all singles and pairs. Joint equals base minus final. Residual equals joint minus single_sum. Board is a count after placements at minute 1440. All other outcomes use request-minutes.
- [Orders](results/paths.csv) contains six sequences per block. The R, D and C columns give each change's incremental saving when introduced at its position in the order.
- [Ranges](results/ranges.csv) gives extrema and exact averages by change. Both-sign flags require a strictly positive and a strictly negative contribution. The final flag compares the two groups' joint savings.

## Human decision table

Treat the common schedule as a single supporting example if retained. Document the shared provenance across all affected projects. These are proposed decisions, pending actual authors' review of questions, data, analyses and any related work. The register maps exercises to candidates. It cannot demonstrate actual reuse in an article.

| Pair | What stays together | Evidence needed to consider separation |
|---|---|---|
| G02 and A02 | Keep reservation and room timing in one worked example. Do not use the protected-vacancy comparison as a desk versus bay estimate. | G02 needs a matched room clock, cleaning workload and route evidence. A02 needs an equal-spend desk versus staffed-bay comparison with finite transfer places and mean and tail waits on separate day streams. |
| G02 and G05 | Count the same turnover and wait only once. The shared ward cannot validate an operating schedule. | Require matched procedure, recovery and staff timelines, dependence between procedure duration and bed use, emergency demand, next-day carryover and cancellations or overtime per scheduled list. |
| G02 and G18 | Keep line 294 as one capacity state. The reserve rule supplies no message exchange test. | Require versioned site definitions of usable capacity, matched identifiers and timestamps, then separate delayed messages from mapping errors and count failed transfers against independent reference states. |

If distinct evidence cannot be established, retain the linked calculation once, withhold separate claims and have the humans consider consolidation. The overlap screen alone cannot settle novelty or duplication. The [source model](../ward_chain/design.md) contains hypothetical times, common request prefixes and no intervention price. These 68 blocks are dependent design settings. No confidence interval, real savings, staffing recommendation or clinical inference follows.

## Reproduce privately

From this folder with standard Python 3.14.7, use a fresh subdirectory name for the last command. The [seven checks](checks.txt) include source lines, comparison to 136 historical schedules, reconstruction of the audited outcomes from all 10,880 episodes, direct algebra independent of the subset routine, all 408 paths, corrupt controls and byte regeneration. These are automated checks by a second calculation against the same logs. Independent human replication remains pending.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest discover -v
python3 -B audit.py replay
```
