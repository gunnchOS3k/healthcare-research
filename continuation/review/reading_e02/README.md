# E02 | Is waiting for confirmation worth a retry slot?

Private reading room v1 • 1 January 2027 UTC • [original question](../dossiers/E02.md) · [primary sources](sources.md) · [route checks](routes.md) · [pre-run design](design.md)

**Finishing a report first works less consistently when confirmation is late.** Under the original four-loss burst with every status known and both retries successful, finishing the most nearly complete report rescued 9 reports across 12 starts, versus 6 for the oldest missing position. With four late notices and a failed final opportunity, waiting for full status confirmation rescued 30 versus 27 across 144 matched frames. That small advantage conceals nine losses. These are exact counts on invented cases, without empirical weights.

## The same two opportunities

A frame contains three reports of four distinct positions each. Exactly four original positions are lost. Keep all twelve originals. At tick 12 hide the status of four consecutive positions until tick 13, including any successes. Cross each of 12 possible outage starts with all 12 notice starts, wrapping around position 11. Failing a slot disables it even when a rule would have idled. Scores below are **newly completed reports**, added to the 180 already complete across these 144 frames. Each report is due 12 ticks after its own last original position.

| Failed opportunity | Oldest confirmed gap | Certified finish | Provisional finish | Fallback | Certified wins / ties / losses vs oldest |
|---|---:|---:|---:|---:|---:|
| Neither | 66 | 99 | 105 | 105 | 36 / 105 / 3 |
| Tick 12 | 36 | 72 | 72 | 72 | 36 / 108 / 0 |
| Tick 13 | 27 | 30 | 45 | 39 | 12 / 123 / 9 |

Certified requires all four statuses for its candidate report. Provisional counts confirmed gaps only. Fallback tries the oldest gap when certified would idle. No rule resends an unreported position. These are three possible extensions of an earlier full-information rule. The previous exercise did not specify how to handle silence. Attempt counts also differ. With no failed slot, provisional and fallback both rescue 105 but consume 165 and 276 opportunities respectively. Attempts are a count, without a measured energy conversion.

## A missed report even when the first decision could have worked

Find [examples](results/examples.csv) with Burst, grace 12, four hidden notices, last slot failed, loss start 3 and notice start 9. Positions 3, 4, 5 and 6 were lost. Notices for 9, 10, 11 and 0 are pending. The delayed notices all turn out to be successes. The four simple rules rely on explicit notices and do not infer hidden statuses from the experiment's fixed loss total.

1. At tick 12 oldest sends 3 and completes R1. Certified lacks confirmation for 0 in R1. Three known gaps in R2 cannot fit the two slots. It idles.
2. At tick 13 all statuses are known. Certified now sends 3, but the opportunity fails. R3 was complete in both cases. Oldest finishes with two complete reports and certified with one.
3. Across the 60 frames of this schedule where no delayed status was a loss, certified recovers 12 versus oldest's 15. All nine losses occur here. [These strata](results/by_hidden.csv) explain results after the fact. No live rule receives the hidden-loss count as input.
4. Even when both slots work, try loss start 2 and notice start 3. The only visible gap at tick 12 is 2. Oldest sends it before learning that 3 is missing and can finish R1 next. Certified idles, leaving two gaps each in R1 and R2 for one slot.

## Distinguish a policy failure from a lack of information

For each visible state, [enumerate the permitted first actions](results/choices.csv) and take the best single action over all consistent cases. At tick 13 there is time to complete at most one remaining report. The [ceiling calculation](results/limits.csv) gives each of three failure calendars equal weight. It assumes the loss class and its design are known, so it can exploit patterns that the four simple rules ignore. A hindsight comparison additionally knows the realized failures and true statuses but still can send only confirmed missing positions.

* With burst losses, grace 12 and four delayed notices, 144 distinct visible states identify the 144 underlying mask and notice combinations within this class. The same-information and hindsight maxima coincide at 225 rescues over 432 cases. Certified achieves 201, provisional 222. A small constructed loss family can create an overly favorable impression of what is inferable.
* Across all 495 original loss sets, 12 late-notice blocks and three impairment calendars, there are 17,820 cases and just 1,956 visible states. The attainable maximum is 17,817 rescues versus 17,829 with hindsight. The difference widens from 12 to 390 at grace 9 when R1 must finish by tick 12. Totals can exceed frame counts because a frame can rescue two reports.
* To verify a strict gap, withhold notices 0, 1, 10 and 11 and observe missing positions 2 and 8. Two additional losses among the four withheld give six possibilities. Cross three impairment calendars. If both hidden losses are 0 and 1, sending 8 first earns three rescues across the three calendars versus two for sending 2. If both are 10 and 11 the preference reverses. The four mixed pairs each earn one with either first action. Fixing either action yields 3 + 2 + 4 = 9. Hindsight yields 3 + 3 + 4 = 10. Idling yields four. These are conditional bounds within a tiny specified action set.

## Reproduce and interpret

Run in this folder with standard Python 3. The [offline calculation](reports.py) checks all 2,730 [control rows](results/controls.csv) before writing results. [Tests](test_reports.py) use a separate binary representation, every possible final action for bounds, identical first actions under identical observed inputs, both slots failing, repeat attempts, deadline edges and byte regeneration. [Test receipt](tests.txt).

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B reports.py
shasum -a 256 -c checks.sha256
~~~

Use [paired totals](results/pairs.csv), [full metrics](results/metrics.csv) and [strata](results/by_hidden.csv) keyed by shape, grace, hidden notices and failed slot. Counts retain circular start multiplicity. Census is the separate full subset enumeration, including masks in the two earlier families. Never pool the three. The [trace](results/examples.csv) covers both circular families. Minus one denotes an idle tick or no withheld block. Unresolved attempts include failed or successful attempts on reports left incomplete. Completion delay sums over rescued reports only. Compare its denominator before comparing delay totals.

This exercise changes status timing and slot reliability in [HC-01](../service_recovery/README.md). There is no signal, validation, record content or motion interpretation here. [B03](../dossiers/B03.md) and HI-03 depend on other evidence. Receipt of every position says nothing about plausibility or meaning. [The lead gives conflicting loss values, and a closer study already uses queued repeat requests](sources.md). Neither supplies this impairment schedule. Needed next are independently justified frame and notification behavior, a credible comparison with existing deadline-based scheduling, separate storage and power accounting, held-out nonuniform traffic and error patterns, and human verification. No system reliability, clinical outcome, publication readiness or individual work claim follows.
