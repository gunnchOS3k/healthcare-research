# E02 | Which copy can still complete a report?

Private exploratory specification v1 • 1 January 2027 UTC. Historical cases already inspected. Lock the following new comparisons locally before calculation. All inputs are fictional position labels. No sensor, waveform, real communication, receiver checking or patient information.

## Control and clocks

First reconstruct all rows of the initial [count comparison](../../transport/HC-01/challenge.md), its uniform subsets curve, and both the frame and aggregate exports of the [two-retry extension](../service_recovery/design.md). Keep the original multiplicities, retention cutoffs, inclusive deadlines and unused-slot convention. The earlier four-loss burst with full storage and 12 ticks of grace is the reference.

Keep all twelve original positions, representing three reports of four, received or lost at ticks 0–11. Exactly four initial losses in each frame. Evaluate twelve circular burst starts and twelve circular every-other starts separately. In a separate robustness census take each of the 495 four-position loss sets once. These case sets overlap. Never combine them into a single population.

* At tick 12 the decision maker sees either all original statuses or all but four consecutive status notices, wrapping at position 11. Cross all twelve notice starts with every loss mask. Notices hide successes and failures alike. These are status delays only. Actual successful originals count immediately. At tick 13 all original statuses and the previous retry outcome are known. A pending status cannot be retried. Once confirmed missing it may be sent if still retained and timely.
* One possible delivery at each tick 12 and 13. Either both slots work, the first fails or the second fails. An impaired slot fails if used, even when a policy could have idled it. A failed attempt consumes that slot without changing the missing set and can be retried at tick 13. No rule knows the impairment schedule in advance. This is a calendar stress, independent of attempts, rather than assuming a fixed number of attempted transmissions must fail.
* A report counts once if all four distinct positions arrive no later than its last original tick plus grace. Primary grace 12 matches the earlier illustration. Also test grace 9, so report 1 expires at tick 12. Retention remains twelve including positions already delivered. No speculation on unknown positions, no arrivals during retries.

## Decision rules

1. **Oldest** retries the lowest confirmed missing position still eligible.
2. **Certified** applies the earlier finish rule only to reports with all statuses known. Require the full outstanding set retained and able to fit remaining slots by deadline. Sort by fewest missing, earlier deadline and ID. Send the lowest missing position or idle if no report qualifies.
3. **Provisional** applies that rule counting only known gaps. Unreported positions contribute nothing to the decision score and still require actual delivery to count.
4. **Fallback** uses certified, switching to oldest only when certified would idle. The same rule applies to each tick.

Keep the choice function independent of ground truth. On complete information the two finish variants coincide with the historical finish rule. The fallback can spend additional retries without completing additional reports.

## Prespecified assessment

Primary contrast is certified minus oldest rescues under burst, grace 12 and four delayed statuses, separately under each impairment. Compare with the no-delay cases, the two alternatives and the other mask classes. Count floor, mean, exact paired wins, ties and losses, unused slots, failures, attempts on reports still incomplete, and summed rescue delay in report-ticks beyond last original. For each delayed group also separate alignments with 0–4 actual losses hidden, retaining denominators. These post hoc information strata describe the cases and cannot be used to choose at tick 12.

Calculate an exact bound under the hypothetical equal weighting of the three impairment schedules and of the masks and notice positions within each group. At tick 12 group indistinguishable frames by withheld statuses and observed missing positions, holding mask class and grace fixed. Enumerate idle and every confirmed eligible retry. At tick 13 finish an eligible singleton if possible. Pick the single first action maximizing total rescues over all hidden possibilities in each information group. Compare with a hindsight bound choosing the best first action separately per realized case under the same restriction to reported gaps. Count the information groups and exhibit any strict difference. Both are arithmetic ceilings for the stipulated case weights, with no estimated probabilities, energy model or real performance claim. Verify with an independent enumeration of feasible completions, an observation consistency test, a hand trace, historical comparisons and byte-level rebuilding. A separate both-slots-impaired test must recover nothing.
