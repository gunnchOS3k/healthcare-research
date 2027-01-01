# HI-02 • Board discussion · Synthetic exercise
## 1. Decision
Send fictional visit records through FHIR, a health data exchange standard. Compare the returned records with the originals and list lost fields.
## 2. Evidence
# Exchange review • fictional visits
**Decision.** Fund a private rehearsal that checks subject identity against a separately retained source. A parser alone missed the reassigned encounter and flipped status. The local checks also missed both until comparison. Reconciliation adds storage, reconciliation time and access-control costs. No cost data were measured.

**Board brief.** Two correct control exchanges and two undetected semantic edits make a useful counterexample. The inactive record must remain visible in audit to avoid systematically excluding such encounters. Stop if source reconciliation is unavailable. Measure review minutes and disagreements for new synthetic records before expanding. Which additional source would establish identity if both records came from one erroneous feed?

**Portfolio evidence.** Inspect visits.json, recovered-visits.json and trials.csv for reassignment. No live connection.


## Evidence to put on the board
Read outcome from lines 2 and 4 of comparison.csv. The values are match and reject. Change active field from present to removed. Read as exchange status. This is a practice contrast.

## Cost, distribution and next measurement
Budget one manual correction per exception. Can a record without a stable reference reach the wrong destination?
Give a one-minute response. Put resource use and actual cash outlays on separate lines. State who could be excluded, which local measurement you would request and how large a change would reverse your decision.
## 3. Challenge
Which assumption about stream is most fragile? Show the relevant case in comparison.csv. Give an alternative, a cost not captured and the first measurement that could reverse your choice.

## Portfolio record
Health informatics and interoperability • Informatics. Intended deliverable — Versioned FHIR examples and round-trip validation report. The current exercise is applied pilot. Bring your independently rebuilt file and a dated decision to an interview. State which parts you authored, where you needed help and what is unverified. No individual achievement is recorded.