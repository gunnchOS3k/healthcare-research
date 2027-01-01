# Research office · What can a fixed calendar deliver?

[Practice kit](Practice.zip) · [Seven-stage exercises](lesson.md) · [Worked key](answers.md) · [Design](design.md) · [Original pilots](../../researchoffice/README.md)

These private AI-assisted exercises use only existing fictional inputs. RA-01 and RA-04 share packet identifiers and document dates. They use different clocks for setup and transfer. RA-03 has its own weekly request stream. None of the outputs represents a real study, a compliance check, a review decision or permission to act.

## 52 · RA-01 · Move the same eight shifts

[Startup timeline](timeline.md) · [80 decisions](results/RA-01.csv) · [1,200 version histories](results/setups.csv) · [3,216 coordinator shifts](results/shifts.csv)

Under deadline order with revisions active, no use-scope delay and no closure, the temporary coordinator has eight six-hour shifts. Moving that window from day 3 to day 7 leaves the same number on time. It changes **which** packets finish by deadline. P03 loses its timely finish and P08 gains one. Waiting falls by 12 packet-days. The day-7 plan clears every file ready by day 30.

| Second seat | On time out of 12 | Ready work still open on day 30 | Current setups complete | Waiting days | Work hours | Of which retired |
|---|---:|---:|---:|---:|---:|---:|
| None | 2 | 1 | 9 | 69 | 168 | 36 |
| Start day 3 | 6 | 1 | 9 | 43 | 198 | 60 |
| Start day 7 | 6 | 0 | 10 | 31 | 198 | 54 |
| Start day 12 | 4 | 0 | 10 | 31 | 192 | 48 |
| Full term | 9 | 0 | 10 | 8 | 222 | 78 |

For the day-7 window, competition for seats accounts for five missed deadlines and documents for one. Delay positive use-scope dates five days and the same plan misses eight deadlines at the document step and four at the seat step. A reduction in queue time can reflect fewer files being ready. Categories use the first failed condition at the latest possible start under the exercise's rules. They are descriptive, and they cannot establish that removing one constraint would save every affected file.

Use the first five columns to match the decision to its ledgers. The version-one control ignores later revisions. The active setting restarts setup from zero when a version changes. Deadline status remains attached to the version in force at deadline. Retired hours include completed work later replaced. The two held files at day 30 are P04 and P09 in the active runs. Actual rework, permissible overlap, staff continuity and the role of each milestone require separate validation.

## 53 · RA-03 · Can relief be placed more effectively?

[108 decisions](results/RA-03.csv) · [1,404 weekly allocations](results/weeks.csv) · [Trade-off curves](results/tradeoff.svg)

Every row below uses 156 hours of relief at $45 an hour, reserves 16 teaching hours each week and experiences eight hours absent in weeks 4, 8 and 12. Each covers all 1,206 mandatory service hours. Moving relief from even installments into a schedule fixed for disruption restores eight teaching hours and completes another four hours of research work.

| Relief plan | Teaching missed | Research hours assigned | Backlog at week 13 | Sum of weekly backlogs | Peak relief in one week |
|---|---:|---:|---:|---:|---:|
| Even | 8 h | 220 | 9 blocks | 65 block-weeks | 12 h |
| Planned for normal attendance | 0 h | 224 | 8 blocks | 43 block-weeks | 28 h |
| Planned for disruption | 0 h | 224 | 8 blocks | 25 block-weeks | 28 h |

![Teaching targets and completed research hours for fixed 156-hour relief plans](results/tradeoff.svg)

The first four controls are weekly teaching target, quarterly relief hours, fixed plan and actual attendance. The normal and stress plans use only the planning case to set their weeks. There is no adjustment after the actual attendance scenario is selected. With normal attendance, the normal plan at 16 hours completes 248 research hours versus 232 under the disruption plan. A plan's feasibility flag checks mandatory service and teaching only. At a target of 24 hours with disruption the even plan delivers 148 research hours while missing 30 teaching hours. The disruption plan meets both mandatory targets and delivers 120 research hours. Treat hollow markers as infeasible. Lines connect tested targets only.

The fixed relief pool assumes identical skills and interchangeable hours within each week. A 28-hour peak may require different staffing arrangements from 12 hours each week. Verify demand, minimum coverage, usable teaching time, relief availability, cost and staff qualifications before generalizing.

## 54 · RA-04 · Does a complete file survive the handoff?

[Review flowchart](routing.md) · [720 daily status records](results/tracker.csv) · [108 decisions](results/RA-04.csv) · [1,944 transfer histories](results/handoffs.csv)

At five-day scans, three days of transit, one daily receiving slot and no added use-scope delay, P01 changes version just as its first transfer becomes due. Both methods block stale transfers. Checking for obsolete items every morning frees one slot and cuts waiting from 87 to 84 packet-days. Each method sends ten current packets by day 30. The added morning work has no modeled cost.

With scans every ten days, seven days in transit and validation on arrival, one daily slot transfers eight current versions by day 30. Two slots transfer nine. P11 version two is complete but still traveling at either capacity. P04 and P09 remain on document hold. For P12, increasing capacity is decisive.

The first five controls identify the receiving policy. The tracker uses document delay, day and packet without any queue assumptions. A false-route flag measures a potential lookup error if versions were mixed. A blocked transfer uses a slot. A removed transfer leaves the queue before reaching the slot. A retired transfer was valid when sent. Waiting counts only complete active versions still unsent at day end. These measures describe different events. The exercise omits downstream review and the effort needed to check revisions.

## Verification and restart

Run inside this directory with standard Python 3.9 or newer. Use a fresh name for the replay. The local [freeze time](frozen.txt) and [input list](inputs.sha256) cover the rules and pilot files. No public registration is implied.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [six pilot comparisons](results/controls.csv) match across 610 rows. The [checks](checks.txt) reconstruct assignments using future shift reservations, optimize the entire relief grid backward, enumerate 1,536 short allocations across six settings and book the earliest available receiving slots directly. Replay compares every generated file byte for byte. To practice from scratch, extract [Practice.zip](Practice.zip) to a new folder and open lesson.md. It contains the three source inputs and teaching instructions only.

The [RA-02 exercise](../grant_calendar/README.md) uses unrelated proposal identities and month units. [G13](../dossiers/G13.md) still requires a justified project crosswalk, a shared funding calendar and validated deadline, version and workload assumptions. [A03](../dossiers/A03.md) needs distinct district, access and staffing evidence. Human review of design, source interpretation and independent learning remains outstanding. No manuscript or approval status changes follow from this exercise.
