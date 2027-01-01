# D02 timing extension • 1 January 2027 UTC

Internal exploratory decision test. The original regional, synthetic shuttle and one-line timetable results were known. This specification precedes implementing or running these fixed appointment tests. Use only retained files. No outside lookup or contact, person records, simulated ridership or manuscript changes.

## Action and primary criterion

Could one **fixed** appointment start with one preselected outbound row and one preselected return-direction row pass a timing screen across the entire specified uncertainty set? Count distinct starts, not departure rows, clients or transport capacity. Report Tuesday and Wednesday separately and show the intersection of starts across both. A candidate is suitable only for deciding what to verify. The retained material does not establish scheduled appointments, a connected safe path, current service, access from home or return to the origin. Treat any missing or unusable physical link as an absolute failure in a separate branch. Verified complete routes remain zero regardless of timing.

The retained timetable uses local minutes after midnight. Keep opening 540 and closing 840 Tuesday or 1020 Wednesday. Test a hypothetical 10-minute pre-start check-in within opening hours, a 10-minute minimum return boarding allowance, appointment grid every 15 minutes aligned to midnight, and at most 90 idle minutes separately before service and before boarding. All boundaries inclusive. Waiting before check-in, including time before opening, counts toward the first idle limit. This assumes a place to wait. No such place is established. Wait limits and buffers are design choices without operational validation.

## Unknowns and rules

Condition first on both transfer directions being usable. For every fixed triple of nominal start s, outbound row i and return-direction row j, allow every whole minute of added inbound delay from 0 to 30, each direction's transfer from 5 to 30 independently, and service duration from 120 to 180. Keep the return stop's listed time fixed. Primary actual start is s. For timing drift stress let actual start be s + e for e from zero through 5, 15 or 30 minutes. Check-in must still be complete by the nominal start. No return hold or adjustment after booking. All combinations of the declared ranges are allowed, with no distribution.

1. Require s − 10 no earlier than opening. Stop-out time plus inbound delay plus first transfer must be no later than s − 10.
2. First idle time is actual start minus arrival minus 10. Require it between zero and the wait cap. Finish by closing.
3. Finish plus the return transfer plus 10 must be no later than the chosen return stop time. Second idle time is the time left after subtracting all three components. Require it between zero and the same cap.
4. Use the same row pair throughout the uncertainty set. Report all passing appointment windows in integer minutes and the grid counts. Show minimum wait cap for any appointment across timing drifts. Break ties by earliest nominal time then lower outbound and return row. A missing candidate has no numeric minimum.
5. Stress wait caps 60, 90, 120, 180 minutes and unrestricted. Compare 1-, 5-, 15- and 30-minute grids. Repeat the primary grid and cap with one return-direction row unavailable in turn. Retain all tests even if no candidate survives. Compare with a single optimistic timing case, transfers 5 each, no delay, no start drift, service duration 120. No relative frequency represents a probability.

## Integrity

Pin the historical inputs before running anything. Independently reproduce the old four area rows and 24 combinations and compare with the linked practice file. Keep geographic weights out of the one-line decision. Check closed-form feasible windows against separate direct minute enumeration including interior conditions and threshold equality. Test disconnected links, empty cases, temporal monotonicity, ties and byte-level reproduction. Human review is needed for applicability, schedules, waiting safety, accommodation, the address discrepancy and all operational interpretation.
