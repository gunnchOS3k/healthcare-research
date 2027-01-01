# A02 · Reporting audit of the equal-cost experiment

Private review aid dated 27 December 2026. No manuscript edited. The baseline public A02 and this simulation are different versions. The checks below concern only [the new experiment](../operations/protocol.md). Locations use filenames and procedure names, as no paginated submission exists.

Source checked in the [Monks et al. primary article](https://doi.org/10.1080/17477778.2018.1442155), Tables 3 and 4, sections 5.2–5.7. The 20 item numbers refer to the published reporting framework. Below is an original audit, without a reproduced checklist. [Implementation](../operations/run.py), [generator and method](../operations/protocol.md), [technical checks](../operations/test_run.py), [saved summaries](../operations/HA-01/results.csv) and [numeric audit](results/HA-01.csv) locate the supporting artifacts.

## Flow schematic for 2.1

```text
requests during [0,480) -> arrival queue -> first available desk
                                                  |
                                           intake complete
                                                  v
depart <- observation in first free bay <- transfer queue
   |
   +--> ten-minute reset --> bay available again
```

Entering the transfer queue frees the desk. Queues are unlimited. Visitors never abandon or switch lines. Observation ends the visit. Each reset holds its own bay without using a shared worker. No cross-day carryover.

| Item | Audit location and observation | Remaining reporting or validity work |
|---|---|---|
| 1.1 | protocol.md lines 5–11 and HA-01/memo.md specify one extra staffed resource under equal incremental contracts. | Establish real decision ownership before deployment. |
| 1.2 | outcomes, interval and this folder’s audit function define daily waits, long share, close counts, overrun and paired error. | Provide published table identifiers if permitted. |
| 1.3 | outpatient enumerates three policies in 12 cells. Only usual unscaled uniform demand is primary. | Sensitivity comparisons cannot support post hoc winner selection. |
| 2.1 | The schematic above adds the missing overview. | Author review of layout and terminology pending. |
| 2.2 | queue lines 56–76 and the diagram trace resources to exit. | Validate reopening and no abandonment against intended setting. |
| 2.3 | POLICIES and outpatient alter one capacity or demand assumption at a time inside a crossed grid. | No interaction with real skills or breaks represented. |
| 2.4 | queue uses availability heaps, sorts transfers by finish then visit ID and appends turnover after exit. test_second_queue checks a distinct finish-list implementation. | That independent implementation tests day one only. |
| 2.5 | demands carries ID, arrival time, intake and stay. The diagram links two activities, queues, resources and release. Entry stops at minute 480. No intermediate diversion. | No priority groups or separate cleaning crew. |
| 3.1 | The protocol records synthetic times and fees. Original HA-01 offers conceptual context. No empirical input. | No external source verifies realism. |
| 3.2 | demands lines 39–55 sets exponential arrivals in three blocks, uniform desk durations, alternative observation shapes and scale. POLICIES holds unit counts. | Confirm sensitivity range or calibrate. |
| 3.3 | Raw draws enter queue without trimming. Six-place CSV formatting occurs after calculation in table. | Input cleaning is inapplicable to generated draws. Do not treat rounded day-one inputs as identical to full precision. |
| 3.4 | Protocol lines 5–11 assume a fixed $600 through-drain contract. Resources never pause. | No quoted price or actual wage data. The difference threshold is illustrative. |
| 4.1 | queue initializes all resources at zero each day. No warm-up for the terminating empty-start experiment. | Check sensitivity to nonempty opening queues. |
| 4.2 | demands stops intake arrivals at 480. outcomes reports status at 600 and complete drain even after 600. | No multi-day inference. |
| 4.3 | interval and outpatient use 900 paired days per cell, common requests for all three policies and daily rather than patient weights. | Check assumed precision and empirical uncertainty separately. Conditions reuse seeds. |
| 5.1 | operations/README.md records Python 3.14.7, standard library only. | Recheck before release on an independent installation. |
| 5.2 | demands resets random.Random(8600000 + day) per cell. One stream samples gaps by inverse transform then intake and observation from successive uniforms. Block-crossing gap draws consume a value. | No empirical dependence between arrival and service. |
| 5.3 | queue is serial, event ordered. It completes desk assignments then sweeps the transfer sequence. Free times advance continuously without fixed ticks. | Audit tie behavior when using rounded measurements. |
| 5.4 | Local audit host reports macOS 27.2.1 arm64 and Python 3.14.7. | Original run lacks detailed machine manifest and timings. No performance scaling claim. |
| 6.1 | Source, checks, hashes and regeneration command are under ../operations. Access limited to this workspace. | Distribution, code license, archival identifier and submission files remain unresolved. |

The 12 rows of results/HA-01.csv check all 10,800 day-condition records. Direction 1 means the bay interval clears the negative three-minute margin, −1 means the desk interval clears the positive margin, and zero is inconclusive. A zero tail warning means the protocol's adverse threshold was not met. It cannot establish absence of harm. This reporting audit does not resolve external validity, human review, eligibility of AI-assisted work or authorship.
