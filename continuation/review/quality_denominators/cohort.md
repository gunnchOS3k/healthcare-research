# HQ-03 · Cohort definition and attrition

[Source counts](../../outcomes/HQ-03/inputs/cohort.csv) · [Reconciliation ledger](results/attrition.csv)

An eligible unit is one fictional discharge remaining after the source's repeat rows and short observation windows are subtracted. A documented event means at least one return admission on days 1 through 30. A clear record has complete follow-up with no event. An unknown record is neither established category. No individual matching, new event definition or assumption that an unknown is clear is introduced.

| Program | Screened | Repeats | Short window | Eligible | Initially known | Initially unresolved | Unresolved after all packets |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 112 | 5 | 7 | 100 | 80 | 20 | 7 |
| B | 111 | 6 | 5 | 100 | 90 | 10 | 2 |

Each packet is an all-or-none administrative reconciliation of one program and channel. Only reviewed packets move the source's found events and found clears out of unknown. The budget charges one point per initial phone unknown and two per web unknown. Points are invented workload units. A phone, A web, B phone and B web therefore cost 8, 24, 6 and 8 points. Codes 1, 2, 4 and 8 identify these packets. Add their codes to form the mask. A mask of 15 uses all packets. Never add different masks or add the Both totals to their channels.

Divide known events by eligible minus unresolved for the descriptive observed rate. For the lowest possible full-cohort A minus B gap, treat all of A's remaining unknowns as clear and all of B's as events. Exchange those assignments for the upper limit. Both use the fixed eligible denominators. Each budget includes the zero-packet choice. The gap rule minimizes width then largest unresolved share across four cells. The channel rule reverses those priorities. Ties prefer fewer points, then lower mask. Each distinct packet is selected with knowledge of its pre-existing synthetic reconciliation yield. No costs in dollars or effectiveness claims follow.
