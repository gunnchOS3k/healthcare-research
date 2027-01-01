# A02 · Reporting review for the display experiment

1 January 2027 UTC · Private working checks for the [implementation study](../queue_implementation/README.md) and [error allocation](README.md). Keep these separate from the [initial reporting record](../../benchmark/STRESS.md). Numbers identify areas in [Monks et al., Table 3](https://bura.brunel.ac.uk/bitstream/2438/17183/1/Fulltext.pdf#page=7). See [source and venue restrictions](routes.md). This internal assessment neither certifies reporting quality nor permits manuscript reuse.

## How one simulated opening works

```text
True occupied bays (0, 3 or 6 until minute 60) ──► actual free times
                  │
              display ─────► rush and displayed zero?
                               │                 │
                              yes                no
                               │                 └─► extra bay at 0
                        direct or check
                         /            \
               desk at 10       check until minute 15
                                 /                 \
                      truly empty              truly occupied
                        desk at 25                bay at 15

arrival ─► earliest free desk ─► wait for bay ─► service ─► departure
                    │                              │
             desk freed after intake       bay freed after 10 more minutes
```

The fixed comparison always opens the extra bay at zero. The chart shows the 10-minute handoff and 15-minute perfect check only. Service continues while checking. The simulation never gives the worker information about which future day is worst.

## Item-by-item evidence

| Item | Locate and verify | What remains open |
|---|---|---|
| 1.1 | [Initial question](design.md) fixes display errors per stratum and asks if checking can be ranked. | The decision owner and actual options are unconfirmed. |
| 1.2 | [queue and differences](rank.py) measure daily two-stage wait, share over 60 minutes and time after minute 600 to final cleanup. | No empirical validation of a threshold or preference among outcomes. |
| 1.3 | [Estimate](results/bounds.csv) changes error placement, not demand. The [probability limit](followup.md) was added after the first results. | A simulated sensitivity is distinct from an intervention effect. |
| 2.1 | Diagram above. The error affects dispatch only. Actual occupancy at opening remains fixed. | Confirm the real flow of information and work. |
| 2.2 | Two desks, six bays, one additional worker, no breaks, unlimited transfer space, no abandonment. All arrivals complete service. | Blocked transfers and staff coverage require separate evidence. |
| 2.3 | A rush moves the first six arrivals to zero. Outside a rush the three policies coincide. Wrong occupied reports trigger the same decision comparison. | Only one direction of error, no late update and a perfect recheck. |
| 2.4 | [rank.py](rank.py) scans next-free times, uses request order for tied arrivals and intake completion plus original position for transfers. Selection sorts signed increments and breaks ties by keys. | Independent implementations still share the original inputs. |
| 2.5 | Requests carry arrival, intake length, stay and positional ID. A desk and a bay are held successively. New visits do not replace people occupying bays at opening. | Initial occupants have a release time only and are absent from visit denominators. |
| 3.1 | [Frozen source list](before.sha256) names synthetic inputs and comparators. No empirical arrival or staffing records. | Obtain rights, measurement definitions and independent review before new data. |
| 3.2 | [Original requests](../queue_implementation/audit_queue.py) use rates 4, 6, 4 per hour over blocks of 120, 240, 120 minutes. Intake 12–24 minutes and usual_short stay 24–72 minutes are uniform. | Transfer to another duration regime untested here. |
| 3.3 | Keep original paired draws, sort times within blocks and transform the first six arrivals for a rush. The generator rejects fewer than six requests. No such draw was needed here. | Changing the seed or regime requires an explicit sparse-day rule. |
| 3.4 | Each opening alternative has weight one sixth. Different visits within a day do not reweight that day. Exact quotas hold for realized assignments. | No measured state frequencies, outage dependence, wages or feasible upper limit for check errors. |
| 4.1 | Each scenario begins a new day at zero. Initialize with the three possible occupancy counts. No warm-up or carryover from yesterday. | Continuing service could behave differently. |
| 4.2 | New arrivals before minute 480, then run to final reset. The overrun clock starts at 600. | The model does not follow subsequent days. |
| 4.3 | [Controls](results/controls.csv) recompute the earlier paired mean simulation error from 1,024 draw contributions. [Rank limits](design.md) are exhaustive allocation bounds conditional on those draws. | The sample was inherited to test comparability. Neither sample size nor dependence limits establish precision for real operations. |
| 5.1 | Python 3.14.7, standard library. [Rebuild commands](README.md) and [tests](test_rank.py). | Reproduce in another approved environment. |
| 5.2 | Reuse four streams per draw in [requests](../queue_implementation/audit_queue.py), seeded at 2027010100 + 4 × (1000000 + draw ID) plus offsets 0–3 for count, time, intake and duration. Same requests across strategies. No random draws to choose errors. | No guarantee that alternative generators preserve bitwise results. |
| 5.3 | Serial event-time calculations. No time stepping. Three resource contrasts per draw. Sort days after computing both potential choices. | Extremal ranks use hindsight and are unavailable at dispatch. |
| 5.4 | Local audit host reported macOS 27.2.1 arm64. See the separate portable receipt for its runtime. | No cross-platform certification or independent real-site reproduction. |
| 6.1 | Source, digests and daily allocations retained in the private working copy. Do not distribute. | Code licensing, ownership, earlier distribution, authorship and reuse terms still require human review. |
