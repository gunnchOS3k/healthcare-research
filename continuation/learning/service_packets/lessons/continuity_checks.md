## HW-03 · What expenditure remains after year end?

1. **Predict.** Draw two exit calendars that differ only in timing. Which expenses might shift after week 52?
2. **Read.** In openings.csv, mark voluntary posts and separate recruitment from coverage. The week of exit counts. The hire week does not consume vacancy coverage. At each week allocate internal relief to earliest exit then post ID.
3. **Trace.** Hand-price two overlapping vacancies for six weeks until hire with 40 shared internal hours. Add recruitment once per exit and training once per hire. Draw the cash path through the last hire.
4. **Rebuild the comparison.** Cross 6 or 12 weeks, 40 or 120 relief hours, 0 or 40 training hours, week 52 or the original last hire, voluntary-only or all exits, and both prices. Enumerate each eligible removal subset. For each size give best and worst net, and first size covering the price for some or all subsets. At six weeks, 40 internal and 40 training hours reprice each voluntary pair permanently removed at both prices. Compare separate savings to joint savings.
5. **Work independently.** Use the full design for removal and deferral. Net to each week equals original cumulative cost less changed cost less one initial price. Include week zero. Carry both calendars to the later final hire, even after a temporary recovery. Save every weekly trace at six weeks, 40 hours and $16,000.
6. **Challenge.** Move a hire exactly across the annual cutoff. Check agency premiums and final totals against total vacancy hours. How would a subsequent negative week affect the crossing report?
7. **Defend.** Explain one pair to a budget reviewer. Separate temporary financing from avoided expense and name the missing evidence about actual retention.

## HQ-04 · How long can confirmation wait?

1. **Predict.** Draw the two receiving legs. Which deadline can bind before a task is finally due?
2. **Read.** Match register.csv to events.csv by case and receiving unit. The register supplies the true values. Compare the owner to the appropriate owner_B or owner_C field. A blank is missing. Keep disagreement, missingness and timing distinct.
3. **Trace.** Pick two cases. Draw receipt, acknowledgment, next receipt and true due time on one axis. Record each local status even if the prior leg fails.
4. **Rebuild the comparison.** First try automatic clearance, then require every field including acknowledgment to be present. Both shortcuts add zero work. Then compare strict checks with 0, 5 or 15 minutes added to valid acknowledgment times without contention. For each policy compare cleared chains with both-leg validity under that review time. Count false clearances and new timing losses.
5. **Work independently.** Implement the finite reviewer and owner queues in design.md. For FIFO use release, case and receiving unit. For priority put deadline first. Keep fresh confirmations separate from immutable earlier evidence. Save attempt timelines and both-leg and follow-up counts.
6. **Challenge.** Check equality at handoff, a premature acknowledgment and two eligible follow-ups needing the same owner. Prove no two jobs overlap on one server.
7. **Defend.** Explain the evidence required to verify a correction, an administrative follow-up and actual completion separately.
