# Independent practice • continuity

Extract the [input-only packet](results/practice.zip). Use one worksheet per exercise. Keep your own assumptions, mistakes and corrections. Review the key only after stage five. The examples are fictional and should not be combined into a real case history.

## SP-03 • Handoff responsibilities

1. **Explore.** In tasks.csv identify both transfer legs for T4. Mark whether a valid single role accepted each task. Keep the clocks separate.
2. **Explain.** Describe why a reply with two names or no name fails. Calculate J7’s earliest backup response. Distinguish a late acceptance from a task with no acceptance.
3. **Reproduce.** Start with primary replies alone. Add fallback after 30 minutes unless refused or defective earlier. Use each backup delay with immediate parallel availability. Count misses, cases affected and duplicate replies.
4. **Build with guidance.** Place T1–T5 at minute zero on their respective legs. Use one worker at each desk. Sort requests by minute and numeric task ID. For each available worker take the next waiting task still unanswered. Set start to the later of release and worker availability. Add the backup duration and compare with the primary and due time.
5. **Reconstruct alone.** Rebuild the task map for 30 and 60 minute fallback, simultaneous or 15 or 30 minute spacing and one through four workers. Repeat choosing work that can still finish on time, then earliest deadline. Complete the responsibility checklist. Compare four workers to the prior controls.
6. **Challenge.** With 15-minute spacing, one worker and 30-minute fallback, locate the Desk2 choice at minute 95. Which other task is affected?
7. **Defend.** Explain why a response deadline cannot establish service completion. Identify evidence needed for staffing, duplicate reconciliation and a missing backup.

## SP-05 • Family appointment planning

1. **Explore.** Read families.csv and windows.csv. Add 08:00 to arrival and home cutoffs. Return minutes are durations. Identify any family unable to use the earliest start.
2. **Explain.** Calculate the latest possible start by subtracting the visit and return from the caregiver cutoff. Apply extra arrival time only for bus households. Equality at either limit is allowed.
3. **Reproduce.** For 10:00 and 11:00 starts and 45-minute visits, list each family’s options without delay. Assign in family order to the earliest free place. Compare with maximizing total placements, then bus placements, then family-order preference for the earlier start.
4. **Build with guidance.** Freeze the initial assignment. Add 45 minutes to bus arrivals. Keep feasible offers, forbid new households and calculate losses when nobody can change time.
5. **Reconstruct alone.** Enumerate all initial schedules tying on both initial counts. For each test all three delays and zero or one allowed move. Maximize retained households, then retained bus households and then minimize moves. Use alphabetical family order to settle ties. Choose the initial plan protecting the most in its worst delay. Use the design for the remaining ties.
6. **Challenge.** Open the offline planner and test the original plan with one permitted move. Compare the 09:00 and 11:00 pair. Does scheduling before the delay still improve retention?
7. **Defend.** Explain why one initially unplaced family cannot simply replace another under this objective. State which preferences and permissions remain unknown.

## EX-04 • Evidence screening

1. **Explore.** Keep the six topics in rubric.csv separate. Match records from files.csv to topic and stage. List the evidence required of a reviewer.
2. **Explain.** Distinguish an available file from a verified item with the right role and release. Find two superficially relevant records that fail different requirements.
3. **Reproduce.** At each stage compare v1 and v2 with the naive and version-bound rules. Note that only privacy can be reused in the original policy. Mark each unresolved topic.
4. **Build with guidance.** For v2 at stage three remove one record at a time. Restore the original before each attempt. Repeat removing all files first available at one stage. Identify the largest loss and preserve the witness.
5. **Reconstruct alone.** Compare both release targets and all three stages with privacy carryover allowed and disallowed. Tabulate intact and worst support, initial and newly missing topics and the minimum number of unsupported gates.
6. **Challenge.** Apply the same stresses to v1 at stage two. Does a full screen remain complete after losing one file? What assumption makes a stage-wide loss relevant?
7. **Defend.** Write a short internal hold or reconsideration memo. Explain what cannot be inferred about the underlying product, and separate document availability from substantive review.
