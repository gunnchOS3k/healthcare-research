# Seven stages • Reconstructing a lost receipt

Use the [design](design.md) and [original fictional entries](../../ergonomics/EX-03/inputs/entries.csv). Leave the walkthrough, code and outputs closed until stage 6. No voice recording, participant task or real system is needed.

1. **State the decision.** Choose a fictional destination, Gold. Explain how a value and a receipt answer different questions. Name a cost of reversing a correct entry.
2. **Locate the trigger.** At full uptake, exclude outage rows and number remaining mismatches globally. List month and entry for every fifth one. Explain why the ordinal must continue across month boundaries.
3. **Draw the cases.** Write four cards marked draft Gold, draft Blue, saved Gold and saved Blue. Cover the value on every card. What first action works for every card still labeled draft? What if you cover state instead?
4. **Reconstruct by hand.** For each card assume voice alone, inspect through either route, both fields visible and protected correct saves. Inspection and Finish each cost one. Use the allowed commands in the design. Find the shortest legal trace, then reduce six actions to five.
5. **Change one control.** Keep the six-action rule and cover value only. First protect correct saves. Then permit undoing a potentially correct save. Record solved, held, still-incorrect saves and avoidable undo separately. Give a reason this mathematical relaxation might be rejected.
6. **Check the implementation.** Open the [offline walkthrough](index.html). Try saved Blue first. Tab and Enter advance the suggested command. Reset changes the setup. Stop ends the exercise. Try a draft with a hidden value. Compare your hand results with [traces](results/traces.csv) and explain what the walkthrough does not implement.
7. **Defend the decision.** A reviewer suggests that fewer spoken commands means the lost receipt problem is solved. Compare the denominator for one [primary source](sources.md) to your four cards. Name a new feature that would invalidate one impossibility argument and a human observation needed before real use.
