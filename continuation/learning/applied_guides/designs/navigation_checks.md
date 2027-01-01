## PH-05 · Compare repair orders

Read PH-05/steps.csv. A flag of one blocks the corresponding path until the entire step is repaired. A combined path is blocked by any constituent flag. Begin with keyboard, reader, zoom and keyboard plus zoom. Also test all seven nonempty combinations of the three flags. These are scripted test modes with no prevalence data.

As a control test every repaired subset. For each whole budget from zero through the sum of repair hours, maximize finished paths, then total consecutive successful steps from the start, then minimize hours and choose the alphabetically earliest ascending step string. Record all remaining blockers and first failure.

For the sequencing study one crew finishes each job without interruption. Enumerate all orders. A path completes when its last blocker is resolved. Its extra delay is completion time less total hours for its own blockers. Compare step order, shortest duration first with step ID breaking ties, smallest sum of completion hours and smallest worst extra delay. For the last two use the other measure as the first tie-break and then earliest order. For each hour record completed routes, the maximum possible at that hour across all orders and the gap. Sum the remaining blocked path counts at those hourly maxima for a lower bound on total waiting. Check if any single order attains it.

## PE-03 · Compare support sessions

Use PE-03/labels.csv. English is available. The missing flags override the presence of draft text for Spanish or Arabic. Never infer translation quality from a row. In the initial controls test original gaps, restoration of steps 2 and 3, restoration of step 4, or restoration of all steps. Allow no fallback, one assisted missing step, or unlimited switching to English.

For the new grid compare the original, each single restored step, steps 2 and 3 together, and all steps restored. Use zero, one or two support contacts with no automatic language switch. A single-step contact covers one missing step. A run covers consecutive missing steps. A bridge can stay active across one locally available step and ends after two consecutive available steps. Each newly reached gap resets that count. Stop at the first unsupported gap. Trace the completed prefix, contacts used, steps assisted, first stop and whether the path finishes. Separately calculate minimum contacts needed for the entire sequence. Examine the Arabic run rule with two contacts before and after restoring step 2 alone. Do not add translations.

## PE-05 · Recheck a selection

Use PE-05/controls.csv, choosing one design per step. A defect other than None blocks that step. Cross all choices with an interruption after step 2 or no interruption and with restoration or no restoration. Loss blocks step 3 only if the first two steps were reached successfully and no restoration occurs. Count static defects separately from loss. Retain repair hours and first blocker.

In the new scenarios keep descriptive labels, keyboard operation and clear focus return. Move the fictional Tuesday 09:00 selection to either Thursday 14:00 or Friday 10:00. At initial review or final confirmation withdraw neither time, the selected time, the other time or both. Compare blind reuse of the original time, automatic substitution of a surviving alternative if needed, and explicit recheck. If the chosen time vanishes, recheck stops unless another time survives and the user is allowed one retry. A retry requires active selection and a new review. Cross every policy with zero and one permitted retry. Check both starting choices for symmetry.

Log remaining choices, reviews, reselections, attempts, stale attempts, unrequested changes and valid explicit completions. A review already occurred before a confirmation-time loss. Count a further review for an explicit retry or an attempted selection reaching its first review. Only an available, explicitly selected attempt counts as valid. Rehearse only the safe recheck policy offline, with back, reset and empty-state paths.

## Combined check

At every whole hour for each sequencing rule on the four original paths, cross those paths with three languages. Compare original or step-2 restoration, two run contacts, and explicit recheck when the selected time vanishes at confirmation with zero or one retry. Count how many of the twelve path-language combinations pass all three tests under each setting. The scripts represent independent exercises. No real appointment, consent, accessibility or comprehension is established.
