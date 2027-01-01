# Independent reconstruction • oversight

Extract the [input-only practice packet](results/practice.zip). Use a blank sheet for each project. Each folder contains only earlier fictional files. Keep the [worked key](key.md) closed through step five. Save your work and your explanation of every mismatch. No learner completion has been recorded.

## AI-04 • Monthly brief

1. **Explore.** Open AI-04/inputs/briefs.csv before the source file. For D01, D06, D08 and D11, divide late by scheduled. Which recommendations agree with their own numbers under a review threshold of at least one fifth?
2. **Explain.** Open register.csv. Match month and area, then check the count of unique pairs. Explain how a brief can be internally consistent and factually wrong.
3. **Reproduce.** Compare the two counts, scope and recommendation against the source. Award one point per correct field. Count faulty rows, number errors, missing or wrong qualifications and action errors separately. Repeat using only numeric checks. Count misses as faulty rows with no detected field.
4. **Build with guidance.** For M04 transfer one late label from West to East and an on-time label in the opposite direction. Keep scheduled totals fixed. Recompute both action tests. Restore the original before trying M05.
5. **Reconstruct alone.** Make a row for each of six months. For a proposed shared exchange budget write every signed East change between minus the budget and plus the budget. West takes the opposite. Discard impossible counts. Start with zero exchanges and zero errors, then add one month at a time. Keep total absolute changes within budget. Save one example per attainable cost and error count. Report minimum and maximum errors for budgets 0, 1, 2, 3, 4 and 6.
6. **Challenge.** At two exchanges, count which rows could individually be wrong. Can one common allocation make all of them wrong together? Repeat for each area, preserving the other area’s feasibility.
7. **Defend.** Explain why a missing pilot qualification matters even when the recommendation is correct. Identify the evidence needed to determine whether any labels actually moved.

## AI-05 • Two-reader exercise

1. **Explore.** Open AI-05/inputs/cards.csv and cover both additional card columns. Preserve the first holds. Match priority using register.csv. List only first-pass approvals.
2. **Explain.** Rank high before routine. Within each group, put visible missing scope or internal contradiction first, then ID. Do not use source counts, correct labels or later cards to decide priority.
3. **Reproduce.** First count original reader misses and clean holds. For the historical comparison give every high-priority case a specialist card, including prior holds. Cost four minutes each. Compare high and total misses.
4. **Build with guidance.** Return to the first-pass approval queue and allow 28 extra minutes. With cards alone, read until four minutes are unavailable. Under agreement confirmation, require eight minutes before each read. Charge four on disagreement and eight on agreement. Stop if less than eight remains.
5. **Reconstruct alone.** Build an escalation matrix and a case log showing priority, first card, cue, position, second card, source check, cumulative minutes and hold reason. Score misses only after the schedule is fixed. Repeat for peer and specialist, priority alone and visible cues, and budgets of 0, 12, 20, 28, 40 and 72.
6. **Challenge.** Reprice source confirmation at two and eight minutes. Identify whether the ranking changes for high-priority misses versus all misses. Give an example where both cards agree on a faulty brief.
7. **Defend.** Explain how to handle a clean hold, an unread high-priority brief and a disputed decision. What would an independent human evaluation need?

## HG-05 • Administrative trace

1. **Explore.** In HG-05/inputs compare decisions.csv and history.csv. Pick D08. List the snapshot, software build, permitted build, role, disposition and reason. Find the fields that remain blank in record.csv.
2. **Explain.** State why a correction category differs from a revised artifact. Explain the difference between an unavailable history and a known mismatch.
3. **Reproduce.** Require a matching snapshot, an actual build equal to both history fields, a Desk or Lead role and a resolved action. A correction needs a reason. A hold stays pending. Count cumulative passes after each check and repeat while M04 history is absent.
4. **Build with guidance.** For a separate comparison match accepted or corrected entries to AI-04 by ID and period. Work only on copies. For D08 repair the number and leave the recommendation unchanged. Then recompute the recommendation from the register. Record what changes and what remains unknown.
5. **Reconstruct alone.** Write an audit table with one row per decision per convention. Leave documentary failures outside the repair score. Repeat with no history missing and each single missing month. Copy the blank template and list any additional evidence fields required. Never invent a reviewer, approval or time.
6. **Challenge.** Suppress M04 and M05 together, then restore only one. Compare oldest-first, most documentary passes and most conditional matches. Break ties toward the earlier month. Extend to every pair.
7. **Defend.** Explain why a correct accepted row cannot prove a prior hold was resolved, and why an independent revised record remains necessary after deterministic replay.
