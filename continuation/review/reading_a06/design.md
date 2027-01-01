# A06 · Pre-computation design

1 January 2027 UTC. Earlier examples, scores and results were visible. [Venue checks](routes.md) and targeted evidence inspection preceded this exploratory extension. Freeze this record, rules and inputs before fresh calculations. Use three fictional departments A, B, C from the same [readiness protocol](../../readiness/protocol.md). No worker records or practical launch guidance.

## Reconcile the baseline

Recalculate the original 54 HS-03 gate choices and 162 scores, 48 HW-04 alternatives and 432 shift cells, 72 DH-04 tests, all 32 combined results, and three lab summary copies. Independently reconstruct the subsequent [two-crew experiment](../launch_support/design.md) including the one-crew controls, 48 readiness summaries, 144 scores, 288 weekly assignments and all 12 summaries over 330 profiles. Keep the original simultaneous five-point training and quality assumption separate from weekly training-or-quality packets. Preserve priority and alphabetical tie breaks.

## Two gates on the same timeline

The previously highlighted comparison has 95% training and quality floors, 25% training score weight, two day crews and no pending records confirmed. Across all six × eleven × five possible confirmed counts in A, B and C, compare fixed initial score order with the previous minimum total waiting schedule (then earliest final eligibility, then alphabetical assignment path). One team gets at most one packet a week, training before quality. A crew can process five training completions or quality repairs in a week. A department completing its last packet in week w may launch at the **start of night interval w**, immediately after that week's day work. No re-ranking after training. Keep both digital remedies active, with two required support roles, at least 95% connectivity and no subsequent loss. Check that all three qualify. Digital support, day/evening trainers, day crews and pooled night help remain separate.

The [original roster](../../readiness/HW-04/inputs/roster.csv) has one regular night trainer each at A and B, none at C. Require one local or substitute trainer per active team on each modeled night interval, including after startup. In addition require one extra night support post per team for L consecutive intervals beginning with launch. Both unmet regular coverage and temporary support consume the same shared pool. A position covers one team-role at a time. No borrowing between weeks or absences. This is a representative night per week, with identical requirements assumed throughout that week. A regular local trainer stays on site. No release from routine duties is presumed. Assume no extra shared commitments before launch. This exercise counts positions, never hours or pay.

Use L = 1, 2, 3 or 4 weeks, pool = 1, 2, 3 or 4 positions. Main case L=3, pool two. Independently stress two held-aside **configurations** with the same two local night posts at AC or BC instead of AB. All departments and confirmed count profiles were already known. New roster configurations do not supply validation on unseen sites.

## Allocation and endpoints

For each day-crew schedule apply both night dispatch rules.

1. **Rank dispatch.** Visit all eligible unlaunched departments each interval in static descending initial score order, ties by ID. Start any that fit, skipping those that do not. Check all continuing commitments. An earlier assignment can constrain later teams.
2. **Earliest completion benchmark.** Keep the exact same day schedule, resources and commitments. Enumerate every team order and assign each start at its earliest feasible time no earlier than its predecessor. Record earliest last launch, then smallest sum of launch times, then start vector in score order. For a fixed order advancing an earlier start cannot increase its active demand at any later start. Its permanent demand is unchanged and temporary demand may only expire sooner. Between starts demand never increases. Confirm against an independent brute force calendar.

Report the signed difference in last launch time (score-based day schedule minus minimum-wait schedule), each start vector, simultaneous first sites and total wait. Additional delay is last launch less last eligibility. Night capacity below a single team's startup requirement gives a structural hold. Maximize sites that can start, name held teams and withhold all-department metrics in that case. Include a trace through the first all-steady interval for the main profile and count whether the training advantage persists, disappears or reverses. Test how often the score leader is among the first to launch. Aggregate only over the 330 profiles separately per configuration. Keep schedules with identical readiness and rank as weighted-by-count computational groups, with each of the 330 profiles explicitly mapped. No frequencies imply probabilities or predicted uptake.

## External arithmetic

From Ng et al. separate primary data, other peer-reviewed and gray sources. From Yuan et al. Table 1 compare designated helpers per employee across units and distinguish the longitudinal response denominator from the initial staff count. These are cross-checks of published counts. Neither source estimates our thresholds, launch duration or shared resource requirement. Retain the first-night counterexample as motivation only.
