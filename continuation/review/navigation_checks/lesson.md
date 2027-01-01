# Independent practice • navigation

Use the [blind packet](results/practice.zip) and a fresh worksheet. Only synthetic source files are inside. Keep the key closed through stage five and retain your failed cases as well as successes. Use no personal details.

## PH-05 • Prioritize repairs

1. **Explore.** Open the [practice page](results/booking.html). Use only Tab, Enter, arrow keys and Space. Try the empty location and empty time first. Track the focused control after each action.
2. **Explain.** Read steps.csv. A one is a barrier in that route. Combine keyboard and zoom by union. Record the first blocker separately from later unreached defects.
3. **Reproduce.** For every subset of the four steps, sum repair hours once, remove its flags and count routes with no blockers. Among ties maximize the sum of completed prefixes, then prefer lower cost and alphabetical step strings. Compare budgets three and four.
4. **Build with guidance.** Use order 1, 2, 3, 4. Accumulate repair times in that sequence. A route becomes usable when its final required step is repaired. Sum the four completion times.
5. **Reconstruct alone.** List 24 distinct step orders. Minimize total route-hours, then the largest excess over a route’s own minimum repair duration, then alphabetical order. Produce a prioritized brief and test each milestone without undoing a repair.
6. **Challenge.** Add keyboard plus reader, reader plus zoom and all three. Repeat the calculation. Compare with the lower bound from choosing a different best subset every hour. Try doubling text at a narrow width on the practice page.
7. **Defend.** Identify which group waits longer than its own fastest schedule. Explain why a programmatic label or a simulated reader flag leaves important questions open.

## PE-03 • Language coverage

1. **Explore.** In the [guide](results/guide.html), choose Spanish and Arabic separately. Read the five-step map. Distinguish the current label’s language from the English instructions.
2. **Explain.** Match missing flags in labels.csv. Presence of a proposed translation in the file does not establish local availability. Write a separate column for proposed versus available.
3. **Reproduce.** With no repairs count the unaided prefix. Allow a helper to cover one missing step. Then model the earlier unrestricted English fallback separately on paper. What does that comparison assume?
4. **Build with guidance.** Use Arabic, two contacts and a contact ending when a local label appears. Circle consecutive missing steps as one session. Log each session and any stop.
5. **Reconstruct alone.** Try no repair, each one-label repair, steps 2 and 3 together and all five. For each language and zero through two contacts, score one step per contact, continuous missing runs and a bridge across one available label. Record first stop and unreached steps.
6. **Challenge.** Compare Arabic before and after restoring only step two. Change the contact-ending rule without removing the translation. Which result is sensitive to the rule?
7. **Defend.** Explain what would require qualified language and consent review. Identify a non-English user need the prototype cannot serve.

## PE-05 • Reschedule safely

1. **Explore.** Start the [portal exercise](results/portal.html). Change the Tuesday example. Return from review, change the choice and check the updated confirmation text.
2. **Explain.** Read controls.csv. Describe how labeling, keyboard operation and focus return differ from retaining a still-valid time.
3. **Reproduce.** Cross two design alternatives at each step with interruption yes/no and restoration yes/no. A lost selection blocks the third step only if steps one and two were reached and passed. Count static defects separately.
4. **Build with guidance.** Withdraw the chosen time at confirmation and permit a retry. Check that focus moves to the remaining time, no option is checked and review must be repeated after a fresh choice.
5. **Reconstruct alone.** Cross the four withdrawal conditions, two checkpoints, three behaviors and zero or one retry. Record reviews, attempts, stale or substituted attempts and valid explicit completions. Keep the two unsafe alternatives on paper only.
6. **Challenge.** Remove both times. Then repeat using Friday first. At hour six of the minimum-wait repair sequence count route-language pairs that could pass the guide and the withdrawal exercise together.
7. **Defend.** Explain why a submitted action may still fail. Identify what would need testing in an authorized real service before claiming the change succeeded.
