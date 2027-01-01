## PH-03 · What can a field review establish?

1. **Predict.** Distinguish the age of a page review from an organization's current service status.
2. **Read.** Match directory.csv to codes.csv by page. Only the unused external URL column is omitted. The three codes concern explicit intake hours, language assistance and intended service group. A 1 means explicit, 0 undocumented and ? ambiguous. The reason is an earlier reader's coding note. No live verification is requested.
3. **Trace.** Select two pages and count outstanding fields under strict and generous coding. Record why a missing field is distinct from a negative verification.
4. **Rebuild the comparison.** For each coding rule use all pages, then omit one at a time. Count gaps by field and pages with all three fields documented. Compute review age in whole calendar days for the extension.
5. **Work independently.** Follow design.md. For every budget choose a fixed set of checks before observing outcomes. Enumerate subsets of outstanding fields, then leave each selected field unresolved in turn. Compare worst-case complete pages and representation in both regions. Minimize checks subject to representation for every allowed failure separately from the all-success case.
6. **Challenge.** Try a missing audit date and the two ages on either side of the 30-day boundary. Use a two-page toy example to test partial completion and ties.
7. **Defend.** Explain what an independent recode would assess and why no outreach or service recommendation follows.

## CP-04 · How many contacts can one worker send?

1. **Predict.** Sketch distinct send, reply, acceptance and completion events. Which of these does each field support?
2. **Read.** Use only routing.csv and referrals.csv. Interpret case numbers numerically. A named acceptance requires a yes and nonblank owner. Delays begin at send. Never join these fictional IDs with PH-03.
3. **Trace.** Work a compatible case and a skipped first option. In a separate log mark time spent before a backup can be sent. Stop on named acceptance.
4. **Rebuild the comparison.** Use instantaneous sends and no shared worker. Try compatible primary alone with no age limit, then both options in order with ages at most 30 or 90 days. Add each attempted delay before moving on. Compare inclusive 120 and 480 minute deadlines. Keep late and missing acceptances separate.
5. **Work independently.** Add review and ten-minute dispatch work from design.md. If E has a hypothetical owner use a distinct new role. Resolve ties only among equal ready times. Preserve sends and replies beyond both cutoffs. Compute statuses from the events visible by each cutoff and bound possible completions.
6. **Challenge.** Try a primary rejection received while the worker is busy and an exhausted backup limit. Check that distinct case dispositions sum to the full batch.
7. **Defend.** Give the committee a conditional upper bound and explain which evidence remains missing even after an on-time acceptance.
