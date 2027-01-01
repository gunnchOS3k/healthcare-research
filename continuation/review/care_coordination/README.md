# Coordination, family scheduling and evidence

[Private charter](charter.md) · [Frozen design](design.md) · [Family window planner](results/family_options.html) · [Seven-stage guide](lesson.md) · [Practice inputs](results/practice.zip) · [Answers](key.md)

Private simulations • 1 January 2027 UTC • AI-assisted. Each exercise uses an existing fictional fixture. A family code such as F1 has no connection to a role code in the transition exercise.

## SP-03 • A second worker changes one deadline

[Transition map](results/transition_map.csv) · [Staffing and handoff comparison](results/handoff.csv) · [Responsibility checklist](decisions.md)

Each case has two transfers, unit to facility and facility to home. Each leg starts a separate clock. The five cases either arrive together or at the stated spacing within each leg. The prior backup delay becomes a desk service duration after a worker is available. A queue can add time. Both desks have the same number of workers. A primary response at the exact deadline qualifies if a single named role accepts. No task completion is inferred.

With all arrivals together, a 30-minute fallback and requests handled in order, all three staffing plans request nine backups. J8 has no named backup, so its request stays open and its desk demand is unknown. The work minutes below cover only started responses.

| Workers per desk | Gaps at deadline | Cases affected | Started | Desk minutes | Duplicate replies |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 4 | 3 | 6 | 270 | 1 |
| 2 | 3 | 2 | 6 | 270 | 1 |
| 3 | 2 | 1 | 8 | 330 | 3 |

J6 waits until minute 85 and receives an answer at 130 with one worker. Two workers start J6 at 55 and finish at 100, before its deadline of 120. More staff cannot fix J7’s earliest possible response of 75 against a deadline of 45, or J8’s missing backup. The minimum two gaps therefore persist.

Prioritizing still-feasible deadlines changed the gap count in only one of 24 matched comparisons. With fallback 30, stagger 15 and one worker, gaps **rose from three to four**. Desk2 chose J10 at minute 95. Its primary would have replied on time at 120 without backup. J6 then finished at 160 against a due time of 150. The rule does not know future replies. Validate actual workload and escalation responsibilities before extending this exercise.

## SP-05 • Protect the same households before delays are known

[Open the offline planner](results/family_options.html) · [Scenario evaluation](results/scheduling.csv) · [Family-by-family constraints](results/appointments.csv)

Set 10:00 and 11:00 starts, 45-minute duration, 45 extra bus minutes and zero moves. Both initial plans accommodate the same five households including two bus families. Historical tie-breaking starts F3 at 10:00 and F6 at 11:00. The robust plan swaps those two before any delay is observed.

F3’s delayed arrival is 10:25. The later visit ends at 11:45, leaving 30 minutes for return by 12:15 against a 12:30 limit. Four original appointments remain feasible in the historical plan, compared with five under the robust plan. With one agreed move the historical plan also keeps five. A vacant later place is available in this example. No actual consent to a move is recorded.

**The gain is narrow.** Only one of 36 paired delay, duration, window and move settings improves retained count. With 09:00 plus 11:00, 45-minute visits and the longest delay, both retain four. A fresh allocation could place five but would change the cohort. F4 cannot fit even the earliest 45-minute option. The planner’s feasibility counts do not predict attendance or imply household preferences. CSV times are minutes from 08:00 and the planner converts them to clock times.

## EX-04 • A shared evidence dependency

[Evidence appraisal sheet](results/appraisal.csv) · [Availability comparison](results/evidence.csv) · [Every loss](results/losses.csv) · [Conditional adoption memo](decisions.md)

The v2 stage-three index has five of six gates under the earlier privacy carryover rule. No verified independent harms review matches v2. Removing one record at a time leaves at least four supported gates. Removing the group first available at stage three together leaves just one, the reused privacy file E5. If privacy must also match v2, intact support falls to four and the stage-three loss leaves zero. Availability of a group is a hypothetical dependency.

The v1 stage-two index reaches six gates intact. Its worst single-file loss leaves five while its worst stage loss leaves two. No intact complete set survives every tested loss. The replacement floor counts distinct unsupported topics in the adverse case, assuming one file per topic and no restoration. No new evidence has been generated. Nothing here establishes product quality, permission to proceed, treatment effects or real-world availability.

## Reproduction and open work

All 35 historical summaries, 266 trace rows and 35 lab copies match the [reconstruction](results/controls.csv). [Independent checks](independent.py) replay every desk minute, solve each family allocation with a separate capacity-based recurrence and derive gate support from explicit file lists. [Nine tests](test_care.py) include a temporary byte rebuild. A Node harness checks 72 planner states against embedded data using simulated elements. It does not test browser rendering, accessibility or participant experience. See the [verification record](verification.txt).

From this directory use Python 3.10+ and its standard library. Node is optional for the final command. Choose an unused directory on each rebuild.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
node check_view.js
```

Human reconstruction, local workload measurements, family priorities and independent review of underlying materials remain open. No research participation, personal contributions or implementation is recorded.
