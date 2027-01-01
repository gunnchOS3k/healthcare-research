## GH-05 · Employment continuity

Use GH-05/workforce.csv. Match each row to x separately. Compare only if role, months and event all agree. Log mismatches and hold them aside. Check confirmed exits and unknown status are disjoint, nonnegative and together no greater than the starting cohort. In the original control vary unknown retained counts from none to all. Use the starting denominator. Report candidate minus x in percentage points. Require a strict sign for every possible completion before reporting a consistent direction.

For the new endpoint ask who stayed continuously with the same employer. Treat a retained job as continuous employment. A confirmed job departure may be an internal transfer or an employer exit. Do not model reentry or multiple jobs. Allow at most k internal transfers across the two cohorts combined, respecting each cohort’s confirmed exits. Test each integer k from zero through the candidate's confirmed exit count. In x assume successive numbers of unknowns from zero through the full unknown count have been confirmed continuously retained. Other unknowns remain free to take either status. Keep denominators unchanged.

Calculate exact lower and upper percentage-point differences with witnesses, possible equality, and strict ordering. For each k find the smallest number of x unknowns that would have to be verified retained to force a strictly lower candidate rate, or mark impossible. At zero verifications find adjacent transfer caps where a strict conclusion first ceases to hold, if any. Check possible equality using actual counts before rounding. No measured employer, country or workforce effect is implied.

## HE-01 · Training coverage

Use HE-01/tasks.csv. A role needs a skill where its field is one. Every required task has an assessment opportunity. Lesson and drill both must be present for complete coverage. With both absent it is exam-only. A selected teaching block supplies both elements for that task. For the original control compare every subset of Correction, Assurance and Export for desk, analyst and the union of distinct skills. Export covers both roles in this control. Charge each chosen block once according to add_minutes. For union budgets 0, 10, 20 and 30 choose the fewest incomplete tasks, then exam-only tasks, then fewer minutes, then alphabetical plan label. Record ties on the first two criteria. Name plans in Correction, Assurance, Export order joined by plus signs, or baseline.

For the extension count each role and skill separately. Allow any subset of Correction for desk amendment, Assurance for analyst audit, DeskExport and AnalystExport. Each export costs the listed time for its own role. If both roles are released simultaneously, the two distinct export activities may share one instructor session. Otherwise they require separate sessions. Participant time counts each role separately even during sharing. One learner per role, one instructor, no other new costs. Run both release rules at every whole instructor budget 0 through 38 minutes.

Under coverage priority minimize the larger role-specific incomplete count, then the total incomplete, then exam-only tasks. Under exam priority minimize exam-only, then the larger role count, then total incomplete. Save all ties before selecting lower instructor time then alphabetic plan name. Join sorted labels with plus signs, using Baseline for none. Record role coverage and both time totals. Compare release rules at 30 minutes and priorities at 22 minutes under shared release.

## HE-01 · Build the six-task assessment map

Use visits.csv, requests.csv and slots.csv under HE-01, keeping practice and assessment rows separate. Use one pack at a time, working on copies. The item key is local to each pack. Use the highest revision for current status. Preserve earlier revisions. Set aside conflicting statuses tied for highest revision, logging the reason. Use leading zeros in displayed slot codes.

- D1 desk booking. Process requests in order, choosing the first open slot no earlier than requested. A held slot is unavailable. Mark occupied and record new planned item, zone, day slot and first revision.
- D2 desk amendment. After booking, use the earliest remaining open slot satisfying the request. Keep planned status and zone, append a linked next revision, and record earlier and later slots and reason. Stop the change if the reason is absent.
- D3 desk export. From untouched visits list current unambiguous attended items and their slots only, one row per item. Log conflicts separately.
- A1 analyst filter. In untouched visits, count current unambiguous attended items overall, then list and count only those in the east.
- A2 analyst audit. Preserve each sequence with multiple records. Identify revisions and unresolved maximum ties without using file order to resolve them.
- A3 analyst export. From untouched visits count current attended items by zone and in total. Reconcile to eligible records and flag unresolved items separately.

Use the same tasks on the assessment rows only after preserving the practice effort. For each planned activity record an observable requirement and any correction needed before independent reassessment. Scheduling a session cannot establish that learning occurred.
