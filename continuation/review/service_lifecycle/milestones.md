# DH-05 · Traceability and milestone checklist

Private mock product. No product was tested, launched or accepted. Letters and roles refer only to the supplied fixture. The following checks operationalize the requests for a rehearsal. Script counts come from the input tables. Test procedures below are illustrative proposals.

## Feature register after both repair batches

| Request | Proposed independent replay | Script and cases | Accountable role | Latest sign-off day |
|---|---|---|---|---:|
| P1 · Analyst download | Compare sorted row identifiers and duplicate counts before and after export. Require exact equality. | EX 12 | Data | 7 |
| P2 · Desk reset | Enter values in every supported field, reset, inspect each field and require zero retained entries. | RS 5 | Desk | 14 |
| P3 · Keyboard operation | Complete the scripted task using only the keyboard. Record and fail any step requiring a mouse. | KB 8 | Design | 21 |
| P4 · Pending offline work | Save a set of test identifiers, disconnect, reconnect and compare the original and restored sets with counts. | OF 10 | Data | 14 |
| P5 · Language setting | Select the test locale and reload. Require the displayed selection and test strings to remain in that locale. | LA 6 | Design | 14 |
| P6 · Receiving role | Submit each mock handoff. Verify one and only one receiving role in the trace. | HO 6 | Desk | 30 |

The ownership patch assigns Desk to P2 and day 14 to P4. The verification patch changes the supplied P3 demonstration count from seven to eight and supplies the P5 criterion, script and counts. These patches change paper records only. P3 and P6 remain outside a 14-day limit. The [full matrix](results/matrix.csv) retains all requests under every setting, including failures.

## Checkpoints for the 30-day, six-units-per-role pooled illustration

- [ ] **Before day 1.** Confirm the script version, expected result, test data, named sign-off role, permitted independent executor and latest review day. Stop any unsupported delegation.
- [ ] **Day 7.** Allocate P1 to Data and Design for six cases each. Desk has five P2 and one P4. Data retains P1 accountability. Require actual replay evidence before claiming a pass.
- [ ] **Day 14.** Data has six P4. Design has three P4 and three P5. Desk has three P5 and three P3. Reconcile P2, P4 and P5 cases with their assigned owners.
- [ ] **Day 21.** Data has five P3 and one P6. Design has five P6. Verify P3 results against all eight required cases. Record unresolved findings separately.
- [ ] **Day 28 through 30.** Confirm the receiving-role evidence for P6 by day 30. Keep unresolved defects open with a retest owner and new review date. Record sign-off separately from scheduled workload.

In the [execution ledger](results/assignments.csv), this mechanical allocation delegates 27 of 47 case units. It minimizes neither transfers nor specialist work. With execution restricted to owners, P1 alone needs 12 units from Data by day seven, twice the six available. Pooling makes the plan fit only if reviewers are genuinely interchangeable. The schedule assumes all jobs ready on day one and no extra coordination or sign-off time. Evidence of qualification, access controls, workload and actual results remains absent.
