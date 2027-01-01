# HI-01 · Trace one report to its records

[Slots](../../informatics/HI-01/inputs/slots.csv) · [Visits](../../informatics/HI-01/inputs/visits.csv) · [Report trace](results/lineage.csv)

## Encounter data model

| Entity | Identifier | Fields and meaning | Local integrity rule |
|---|---|---|---|
| Appointment slot | slot | booking, encounter claim, imported visit flag | One row per slot. Only booked rows enter the denominator. |
| Completed visit | visit | synthetic subject key, start, end, minutes | One unambiguous visible visit per claimed key, positive elapsed time matching minutes |
| Report snapshot | UTC cutoff, feed delay, variant | denominator, supported links, conflicts, pending claims, minutes | Preserve excluded slots and unresolved keys in the trace. |
| Lineage row | snapshot controls plus slot | original claim, received claim, visible copies, state, supported minutes | Keep original references for retrospective comparison only. |

One booked slot may claim zero or one visit. A visit can support at most one booked slot under the exercise's assumptions. The same synthetic subject can appear on multiple visits. Joining by subject alone would confuse v1 and v3. A booking has no separate date in these inputs. This report cannot describe a service-date cohort.

## Field lineage

```text
slots.booking ── booked? ── no ──> excluded row
                     |
                    yes ─────────> denominator +1
                     |
slots.imported_visit_flag ───────> imported total
                     |
slots.encounter ── blank? ─ yes ─> no documented claim
                     |
                    no
                     |
             unique among booked claims? ─ no ─> shared, hold
                     |
                    yes
                     |
visits.end + feed delay <= cutoff UTC
                     |
visits.visit ── single visible match? ── no ───> unmatched or repeated, hold
                     |
                    yes
                     |
visits.start and end converted to UTC
                     |
       positive elapsed equals minutes? ─ no ──> duration hold
                     |
                    yes ────────> supported +1 and add minutes
                     |
        compare decided status to imported flag
                     |
        freeze report, then compare with original slot key
```

## Follow one number

For the intact 14:01 UTC report with zero added delay, read [the three original visit rows](../../informatics/HI-01/inputs/visits.csv). The first begins at 23:50 on May 1 with offset −05:00. It begins at 04:50 on May 2 in UTC and ends at 05:10. Local midnight does not interrupt those 20 elapsed minutes.

| Slot | Local booking | Imported | Original claim | UTC end May 2 | Minutes supported | Import disagrees |
|---|---|---:|---|---|---:|---|
| s1 | booked | 1 | v1 | 05:10 | 20 | No |
| s2 | booked | 0 | v2 | 10:45 | 30 | Yes |
| s3 | booked | 1 | v3 | 14:01 | 1 | No |
| s4 | booked | 1 | blank | — | 0 | Yes |
| s5 | cancelled | 0 | blank | — | — | Excluded |
| s6 | open | 0 | blank | — | — | Excluded |

The imported and linked fractions both equal 3/4. Follow s2 and s4 to explain the offsetting discrepancy. The documented-link numerator comes from unique completed visits. The imported flag remains a comparison field. If a claim is unresolved, retain its slot but leave agreement undecided. A conflict count of zero on entirely pending evidence would be uninformative.

## Decision boundary

Swapping s1 and s2 claims gives 30 minutes to s1 and 20 to s2. The aggregate and import conflicts stay unchanged. Comparing to the retained original mappings exposes both assignments. Withhold a source-verified interpretation when the key comparison fails. Independent source reconciliation is additional work. The original inputs offer no adjudication mechanism if that reference is itself wrong.
