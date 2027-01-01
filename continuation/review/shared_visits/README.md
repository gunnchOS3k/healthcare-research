# Can the latest message still be ambiguous?

**E03 and G18 • 1 January 2027 UTC.** Private synthetic diagnostic and [source review](sources.md). Three visits appear in both exercises. They are one shared fixture. They cannot stand in for two independent data sources. Resolve any common methods in one description. Retain distinct questions for review only when each has new evidence.

| Question | Working evidence | Still needed |
|---|---|---|
| E03, does a reduced scheduling message identify the correct assignment? | A known three-visit catalog and six permutations of slots. Full identifiers work across both catalogs. Duration works only when unique. | Test duplicates, missing keys, incomplete catalogs, simultaneous edits and actual encoded size. The field test alone cannot define a minimum service. |
| G18, is the destination's reported capacity still usable? | Known issue times separate old from current records even if totals match. This exercise has no staffed capacity variable. | Use a common capacity definition, a mapping version and independent site and time references. Test definition error separately from delivery delay and measure actual decisions under approved conditions. |

## Reconstruct the two prior comparisons

Unzip the [HI-01](../../labs/HI-01/practice.zip) and [HI-02](../../labs/HI-02/practice.zip) practice sets. Both copies of visits.csv have the [same bytes](original_match.csv). Three named visits last 20, 30 and 1 minute. Of four booked slots, three have references. Swapping the first two keeps three supported slots and 51 minutes but places two visits on the wrong slots. This recovers rows 38 and 43 of [the earlier linkage exercise](../arrival_audit/results/HI-01.csv).

Now inspect rows 6–7 of [the revision example](../revisions/results/cases.csv). A repeat of edition one at tick 12 replaces edition three under arrival order. Editions one and three have the same total, but the second visit belongs to a different simulated account. Keeping the largest edition stops this rollback. It cannot fix a newer edition that never arrives.

## Test the distinction

[Design](design.md) · [Attribution table](results/fields.csv) · [Timing table](results/crossed.csv) · [Slot replay](results/slots.csv) · [Revision controls](results/history.csv)

S denotes slot, V visit, A account, M reported duration. Keys are unordered collections of rows with duplicates retained. The word actual denotes the original fictional minutes. Binned means every duration is reported as 20 for this projection only. No one should link real records using these illustrative rules.

1. With S and V, six messages distinguish the six assigned maps for each edition. In the original fixture S and M do too. When every duration is binned, the latter message is identical for all maps. Omitting the slot loses its relation to every visit. With only S and A in edition three every account is the same. All six maps remain possible **even with the latest edition in hand**.
2. With S and V, accepting the largest received edition yields 1,632 current, 1,287 stale and 921 withheld readings in 3,840 scripted ticks. Among the stale readings, 315 preserve the total. A perfectly timely edition notice withholds all 1,287 stale views without creating any additional current view. A three-tick lag leaves 432 stale. A notice does not recover content.
3. Replacing V with the binned duration at the largest-edition receiver gives 2,919 ambiguous and 921 unavailable readings. Zero stale displays in this setting reflect total abstention. Compare against current displays as well. The missing column includes views withheld by the edition rule. The ambiguous column is tested only after that rule.

The four timing rules use the same 192 delivery schedules and 20 readings each. These repeated scripted time points support logical comparisons only. They cannot measure population risks. Run python3 -B -m unittest discover -v here to replay all 768 historic rows, compare the closed-form number of assignments, check both witnesses and rebuild the four files in temporary storage. For a fresh build use python3 -B audit_visits.py fresh where fresh does not yet exist.

**Defense prompt.** A supervisor wants to remove visit identifiers because the duration worked in all three editions. Which assumption can you change to falsify that conclusion? Explain why requiring a timely version notice would still leave the binned message ambiguous. Cite both the number of possible maps and the number of current views.
