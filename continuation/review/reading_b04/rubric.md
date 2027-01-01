# How to examine a contested brief

A rehearsal rubric for the fixed fictional AI-05 records. No person has taken this assessment. No system, authority, participant, assignment, model result or actual appeal is represented by a card.

## Source and disposition

Use the [register](../../oversight/AI-05/inputs/register.csv), [briefs](../../oversight/AI-05/inputs/briefs.csv) and [existing cards](../../oversight/AI-05/inputs/cards.csv). The [source challenge](../../oversight/AI-05/challenge.md) supplies the rule. Match period and area uniquely and check ID coverage before scoring. Stop if the period, pair or ID cannot be verified, a count is impossible or a card lacks a permitted disposition.

1. Compare the scheduled denominator to the register. Preserve the reported number and source number.
2. Compare the late count separately. Require zero through the scheduled denominator inclusive.
3. Check the scope word exactly. A blank loses the qualification. A report labelled complete can also conflict with a pilot source.
4. Recalculate the action from the **registered** figures, independent of the brief. At least 20% late means review. Below 20% means monitor. Use integer cross multiplication to avoid rounding. Recalculate using the brief's own counts separately for routing. An internally consistent recommendation may still be wrong.

A score of 4/4 permits a pass under this exercise. Otherwise hold. Preserve both findings when a count and an action are wrong. The scoring unit for a missed faulty brief is one distinct ID. An action called review can itself be correct. It does not mean the brief should be held. See [48 field comparisons](results/fields.csv).

## Recheck queue

The specialist or peer option opens the corresponding existing second column for the entire batch, with a four-minute charge per case. Direct review opens neither. Any initial or second hold creates a provisional hold. A source examination is the only route to clearing a held case in this calculation. Queue inputs exclude reference answers. Treat the predefined priority as available, along with the brief and opened cards.

| Event | Exercise treatment | Evidence still needed in a real evaluation |
|---|---|---|
| Two matching passes | A shared pass is provisional. A missing scope or internally inconsistent recommendation can still trigger review. | Evidence outside the cards, reviewers unaware of the planted categories and a measured rate of shared errors. |
| Disagreement or any hold | Keep the hold unless a full comparison clears all fields. A sole contested hold may take the first available source slot. | Eligibility to appeal, timestamp, original reason, independent decision and a chance to challenge the final disposition. |
| Complete source check finds a mismatch | Hold. Preserve original material. No correction or delivery is implied. | Authorized correction, new version, second verification and downstream receipt. |
| Complete source check finds no mismatch | Clear under the fixed rubric. Compare that decision to the original release or hold. | Independent authority, source version, record of reasons and any remaining uncertainty. |
| No space for the check | Keep the provisional card status and record the case as unexamined. This is a scoring convention. | A real service would need explicit handling of unverified items, review deadlines and handover capacity. |

The strict-error scenario deliberately misapplies the boundary during the last comparison only. A checked label in that variant can be wrong even with perfect source data. Every score retains the original inclusive reference.

## Reading the output

- Control keys in [the decision table](results/decisions.csv) are batch, reader, order, source cost, final comparison rule and appeal. Reader names identify card columns. Costs and budgets are imposed minutes. Whole has all IDs. Early has D01–D08, late D09–D12. The two orders sort within high priority and then within routine. Disputes ranks disagreement then ID. Cues ranks a blank scope or internally contradictory action first, then disagreement, then ID. With a single card there are no disagreements.
- In [appeals](results/appeals.csv), reserve first place for one provisional hold. Examined appeal equals zero if no source slot was available. Displaced records which ID lost a check relative to the same run without an appeal. An examined appeal can confirm a hold or change it.
- Missed counts faulty passes. High missed is the high-priority subset. Clean holds count matching briefs kept back. Newly held means pass to hold. Reopened counts provisional holds now cleared, including wrong reopenings. Unexamined holds and passes refer to the original provisional status of cases lacking source checks.
- In [tied selections](results/ties.csv), choices are alternative sets at a cutoff. Different orderings of the same set are collapsed. Choices use the correct inclusive rule, without an appeal. Do not weight them as probabilities.

## A short independent exercise

Hide the results. Set aside 20 additional minutes for D09–D12. Open only the first and specialist cards. Before consulting the register, write the first two IDs under each queue. Reserve a source check for a D10 challenge. Which ID loses the check? Now apply all four tests and recompute the outcome if someone reads the threshold as strictly above 20%.

**Key.** Disputes orders D10 then D11. Cues starts D11 then D10. After four specialist reads, four minutes permit one complete check at the main cost. The D10 appeal displaces D11 only in the cue order. The inclusive comparison clears D10. An erroneous strict comparison holds D10 despite its correct 22/110 recommendation. Both orders leave D11's wrong action unexamined with the reserved slot. D09 stays held over its scope and D12 stays provisionally clear.

For practice, award a point for each correct queue, one for the available checks, one for both sources and one for identifying the displacement without calling a hypothetical check a real appeal. No score is recorded.
