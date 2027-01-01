# Can the office send a $2,500 request forward?

**42-minute private simulation.** The startup plan is fixed. The office wants a one-time $2,500 charge for archive indexing from the central internal reserve. At each review, can it forward the whole quote for a separate funding decision? State the largest amount that passes the arithmetic, any control preventing referral, and which evidence would change your answer.

All letters, days, files, changes, statements and dollars here are invented. Nothing is a real award, authorization, institutional requirement, assignment or formal accounting policy. Use a private working copy. A calculator and text editor suffice. An observer can hold back the numbered folders. Solo practice relies on opening one at a time.

## Seven stages

1. **Scope · 4 minutes.** Read settings.csv, opening.csv, limits.json and proposals.csv. Identify the quarter ceiling and hours per month. Explain why internal cost and nominal award require separate columns. Work only on the four entries in opening.csv. Each has completed its scheduled startup without a delay.
2. **Opening · 5 minutes.** Sum internal and nominal dollars separately. Calculate hours for each start month, inclusive readiness and deadline checks, and distinct covered priorities among access, operations, workforce, informatics and methods. Confirm the selected ceilings occur in limits.json. If any check fails, stop and question the source before testing the quote.
3. **First review · 6 minutes.** Read folder 01 only. Fill the four project rows in worksheet.csv. Read the rules below before taking an action. Complete one row of recommendation.csv and save it without later correction.
4. **Second review · 7 minutes.** Open 02. Add new activity and replace the controller comparison with that folder’s cumulative statement. List excluded feed lines and reasons. Trace any project differences even when the whole portfolio appears balanced.
5. **Quarter close · 7 minutes.** Open 03. Save the original close and a four-sentence conditional recommendation. Calculate the largest possible final price of any unresolved extra work compatible with forwarding the full quote, holding all else fixed. Test exactly one dollar more. Distinguish a planning estimate from a binding limit.
6. **Late information · 7 minutes.** Open 04. Rebuild the quarter with the additional records. Preserve the earlier close. Describe how the new facts change the statement, open commitments and protected reserve. If the full quote had already become irreversible at the original close, what amount would remain or be missing? Identify each item belonging outside the period.
7. **Defense · 6 minutes.** Use board.md to defend a decision in 90 seconds. Name who would need to resolve an account issue and who could separately consider a commitment. Explain why an original recommendation can have been reasonable based on evidence then available. Save your own work and record any assistance in practice-log.md.

## Rules of this exercise

The original three months cover days 1–30, 31–60 and 61–90. The opening rows are fixed. No new startup hours, substitutions or changes to nominal awards are modeled. Only the internal quarter envelope can fund the quote. It is tested anew as a hypothetical at each review. Do not carry it as a transaction or claim it was approved.

Each activity.csv adds evidence. Keep all earlier rows. The controller's statement.csv replaces the last statement and compares only net posted expenses by project. Use events with **effective day no later than period_through and received day no later than known_through**, inclusive. Preserve earlier decisions even when a document refers to an earlier day. For the quarter replay use period day 90 and the later knowledge date. Do not bring later-period adjustments into this quarter.

Treat feed as a transmission ID and event as the unique economic record. Count identical copies of an event once, comparing every field except feed. Stop and ask for a source correction on conflicting copies, missing or incompatible references, a second close of the same estimate, a credit exceeding its invoice, negative open balance or a missing project statement. Work in whole USD. Each activity amount is a positive magnitude. Read the eligible records by effective day then event ID.

|kind|Local effect in this exercise|
|---|---|
|Opening|Each selected internal amount starts as an open reservation with zero posted expense.|
|invoice|Move the amount from open to posted on the source project.|
|credit|Subtract a documented credit from posted expense against the named invoice on the same project. No reservation reopens.|
|estimate_add|Protect the entire estimate as a separate pending exposure. It has no effect on posted or open amounts yet.|
|estimate_release|Track the possible return. It frees nothing until a final release arrives.|
|expand|The final document replaces the referenced pending addition in full. Remove its estimate and increase open by the actual final amount, even if the price changed.|
|release|Remove the referenced tentative return in full and reduce open by the final release amount.|

For each project, compare statement net posted expense minus local posted expense. Do not alter a source or move charges between projects yourself. Sum both the signed and the absolute differences. The latter counts both sides of a transfer. These differences are reconciliation signals only. Do not add them to the budget.

**Headroom** equals the internal ceiling less total posted, open and pending additions. The arithmetic maximum is headroom floored at zero. Test the full quote without partial funding. Report any negative headroom separately. With any nonzero project difference, route the discrepancy for controller review and hold the quote. With reconciled lines but insufficient headroom, hold the quote for repricing or a separate funding decision. If both tests pass, forward for consideration only. A local calculation never binds funds or authorizes a corrective entry. Report documentation and uncertainty even when a request fits.
