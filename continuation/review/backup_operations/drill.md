# HG-03 · Paper appointment recovery exercise

Use only the fictional inputs. Assign the roles of coordinator, verifier and review lead on paper. In solo practice label all roles simulated. No real data, systems, contacts, approvals or updates are involved.

## Round one · Freeze the initial list

At minute zero assemble the eight tickets for West. Hide B until minute eight. Treat C as revision one until minute six, then revision two. Group identical requests while retaining both source tickets. One verifier takes four minutes per distinct slot. Use two verifiers. Rank initially eligible slots first and break ties alphabetically. Save that order before revealing changes.

## Round two · Check the clock

Advance the paper clock in four-minute intervals, incorporating changes at or before the end of each interval. Preserve the revision actually seen at review. At minute 12 compare each observation with the latest snapshot. Review any changed slot again before treating it as current. Use the [reconciliation log](results/reconciliation.csv) for debrief only.

| Slot | Paper tickets | First review minute | At first review | Minute 12 disposition |
|---|---|---:|---|---|
| A | 1 | 4 | Eligible | Verifier retains for human confirmation |
| C | 4 | 4 | Eligible at revision one | Revision changed. Return to review lead. |
| E | 7 | 8 | Eligible | Verifier retains for human confirmation |
| B | 2 and 3 | 8 | One deduplicated cancellation, eligible | Preserve both tickets and one decision |
| D | 5 and 6 | 12 | Conflicting move and cancellation | Hold both requests for an authoritative decision |
| F | 8 | 12 | Missing restored slot | Hold pending source confirmation |

A further four minutes can refresh C at minute 16. Its current revision differs from the ticket base. C, D and F still require decisions. Alphabetic review instead observes B absent at minute four and reads C after it changes. It also needs one recheck, this time for B. If the exercise waits until minute 24 to check freshness, the corresponding refreshed log is ready at minute 28.

## Recovery checklist

- [ ] Coordinator accounts for all eight tickets, one duplicate copy, seven distinct requests, six slot decisions and both sides of any conflict.
- [ ] Verifier records source revision, reviewed revision, review time and status. Retain the first observation even when a later revision arrives.
- [ ] At the chosen cutoff separate unreviewed, changed, current exceptions and current eligible records. Their counts must sum to six. Mark an earlier apparent eligibility that no longer holds.
- [ ] Review lead assigns a second check to changed records. Preserve missing slots and contradictory requests as unresolved. A record outside the paper list, such as G, has no paper decision.
- [ ] Keep pending decisions open and identify required authoritative evidence, decision owner, review timestamp and independent final comparison. The drill stops here. No paper change is applied and no notification is sent.

The completion clock covers administrative checking only. Local roles, authorized decision boundaries, measured processing times, unplanned dependencies and resolution evidence remain unknown.
