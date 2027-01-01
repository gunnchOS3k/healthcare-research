## Exchange · AI-04 · Preserving monthly totals

Match the AI-04 brief and register by period and area. Use the register as the fictional reference. Scheduled, late and scope require exact agreement. The recommendation is review when five times late is at least scheduled, otherwise monitor. A brief with any mismatch counts once as faulty. Track mismatches by field separately. Also compare each brief's recommendation to its own numbers.

For each month select a signed integer change to East late and the opposite change to West late. Neither count may be negative or exceed its own scheduled count. Leave all other register cells fixed. Across all months the sum of absolute East changes cannot exceed the exchange budget. Under each common allocation recompute the reference recommendations and compare the brief recommendations. For all areas, East only and West only, minimize and maximize the number wrong across allocations. The latter is max_wrong. Test budgets 0, 1, 2, 3, 4 and 6. Keep one attaining allocation for each extreme.

### Seven stages
1. **Predict.** Explain how a monthly total might remain unchanged after a different area receives one late label.
2. **Explain.** Draw the link from period and area to a brief ID. Distinguish a faulty brief from an incorrect recommendation.
3. **Trace.** Select one month and try each feasible single exchange by hand. Record the denominator and both recommendations.
4. **Compare.** Use all areas. Compare A budget zero with B budget one. Report max_wrong, minimum wrong and a witness allocation for each maximum.
5. **Rebuild.** Walk the months in order, subtracting each absolute change from the remaining budget. Retain only complete allocations. Verify monthly totals for every witness.
6. **Stress.** Compare the sum of separate area maxima to the maximum under one shared allocation. Identify whether the separate witnesses are compatible.
7. **Defend.** Specify an independent check that could establish the area assignment when totals agree.

## Agreement · AI-05 · Which reviews fit?

Use the original AI-04 inputs and the four field checks in Exchange without changing any labels. Join AI-05/cards.csv by brief. Keep first holds unchanged. Queue first passes only. Order high priority before low using registered priority, then ID. Under visible ordering, within each priority rank a missing scope or a recommendation inconsistent with the brief's own figures before other rows, then ID. Do not use reference mismatches or unread cards to rank the queue.

Each peer or specialist read costs four minutes. At zero agreement cost no further check occurs. For positive cost, when a second card passes, check all fields against the register and hold a mismatched brief. If the second card holds, spend only the four minutes and keep the hold. Before any read require at least four plus the entire optional check cost remaining. Stop at the first unaffordable reservation. A faulty brief without a hold counts toward all_missed even if unread. Track high-priority misses and clean holds separately.

Vary peer or specialist, ID or visible ordering, time budgets 0, 12, 20, 28, 40 or 72 minutes and check cost 0 or 4 minutes. Test costs 2 and 8 as a separate extension.

### Seven stages
1. **Predict.** List two different reasons why agreeing cards could still leave a faulty brief unflagged.
2. **Explain.** Separate the visible inputs for ordering from evidence used only during audit.
3. **Trace.** Sort the visible queue by hand. Record time reserved and time spent through the first two reads.
4. **Compare.** Use specialist, visible and 28 minutes. Change A check cost zero to B cost four. Compute all_missed, high-priority misses, unread approvals and minutes used.
5. **Rebuild.** Try every setting, conserving minutes. Recount misses by inspecting unresolved IDs only after scheduling is complete.
6. **Stress.** Compare the optional two- and eight-minute costs. Find the first point where the read sequence changes.
7. **Defend.** Explain why the scripted cards cannot measure reviewer ability and name a separate validation method.

## Proof · HG-05 · A conditional repair

Use HG-05/history.csv keyed by period and HG-05/decisions.csv joined to the original AI-04 briefs by ID and matching period. Require all four checks. The snapshot must be present and equal the period history. The nonblank build must equal both history build and authorized build. Reviewer must be Desk or Lead. Disposition must be accept or correct with a nonblank reason for a correction. Missing history fails the first two checks.

Evaluate only documented entries on a separate working copy. Leave accepted briefs unchanged. For a correction, figure replaces the two counts with the source values, scope restores the reference scope, and rule recomputes the reference recommendation. Under reason_only change only the named fields. Under plus_rule also recompute the recommendation after a figure repair. Count documented entries with no remaining field mismatch as conditional_matches. Keep original records intact. A proposed replacement is insufficient evidence of a checked correction.

Start with full history and then omit each period separately. Never transfer artificial exchanges or reviewer outcomes into this ledger.

### Seven stages
1. **Predict.** Name the evidence needed to tell a recorded intention from a completed correction.
2. **Explain.** Write a checklist for the four documentary checks and the four substantive fields.
3. **Trace.** Select one accepted entry and one correction. For each, mark the documentary passes before applying any repair.
4. **Compare.** Use all period histories. Compare A reason_only with B plus_rule. Report conditional_matches, accepted matches and open corrections separately.
5. **Rebuild.** Omit one history at a time. For each rule reconcile the counts against individual IDs and keep the precise failure reasons.
6. **Stress.** Hide two periods. Restore either one, comparing documented and conditional matches. Break ties toward the earlier period.
7. **Defend.** Describe a check that needs the actual replacement output and an independent reviewer. Do not complete a human attestation.
