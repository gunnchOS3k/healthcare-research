# Informatics | What should stop a message from flowing downstream?

**Service decision.** Rehearse a second identity check in a private test environment. Keep ambiguous records in an exception queue. A structurally valid message can still misstate a source fact.

**Evidence.** In the [HI-02 comparison](../informatics/results/trials.csv), filter to visits. The 11 controlled cases split into two exact round trips, seven local rejections and two plausible source differences. The external schema rejected two cases and the external parser rejected one. These are engineered checks with overlapping scopes. They are unsuitable for estimating a live failure rate.

**Trace.** In [visits.csv](../informatics/HI-02/inputs/visits.csv), v1 belongs to sim-a. Reassign v1 to sim-b. Both people exist. Schema and parser accept the edited collection. The comparison with the original identifies Encounter/v1.patient. Reordering the collection preserves the association. Draw the path from source through structural check, rule check, source comparison and exception handling.

## Three board panels
1. **Choice.** Retain independent comparison where an authoritative source exists. Define which role can authorize correction and log the reason.
2. **Risk.** Shared upstream mistakes can survive every downstream check. Measure review minutes and unresolved identities. Check whether previously inactive records disappear during filtering.
3. **Boundary.** Limit the finding to two invented people, three visits and a narrow local FHIR R4 agreement. No hospital integration was established.

**Challenge.** How could speed make things worse? If identity exceptions are closed to meet a latency target, a plausible error can escape. Rehearse a hold, an authorized correction and a controlled replay before proposing a timeliness target.

[Practice guide](rehearsal.md) · [Routes](README.md)
