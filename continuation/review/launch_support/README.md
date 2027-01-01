# Three launch decisions

**[Open the offline workbench](results/dashboard.html)** · [Seven-stage guide](lesson.md) · [Blank practice packet](results/practice.zip) · [Worked answers](key.md)

Private administrative exercises • 1 January 2027 UTC. Departments A, B and C are fictional. Every exercise isolates a different condition. Clearing any one condition leaves the other launch requirements open. No system was launched, no staff were assigned and no adoption was measured.

## HS-03 • How long does the last department wait?

[Readiness scorecard](results/scorecard.csv) · [Remediation timeline](results/timeline.csv) · [Comparison](results/remediation.csv) · [Pending-record sensitivity](results/profiles.csv)

Set both floors to 95%, training weight to 25%, two crews and pending records to **None** confirmed. Each crew can address five training completions or quality failures in a week. One team can receive at most one crew. Team A needs six weeks of work, B needs three and C needs two. No team passes both gates initially. Scores rank B, C, A.

| Allocation | A clears | B clears | C clears | Total team-weeks waiting | All clear |
| --- | ---: | ---: | ---: | ---: | ---: |
| Highest score first | 8 | 3 | 2 | 13 | Week 8 |
| Minimum total wait, then earliest finish | 6 | 5 | 2 | 13 | Week 6 |

Starting A immediately shortens the last wait by two weeks and makes B wait two weeks longer. The total does not change. With those floors, weight and crew count, the final completion moves earlier in **all 330 possible combinations** of confirmed counts. The gain is one or two weeks. At 85% training and 80% quality, both crews and the same weight, the rules tie on both measures throughout. These counts are unweighted scenarios. No success likelihood or preferred priority follows.

The [input](../../readiness/HS-03/inputs/teams.csv) uses 100 assigned people and 100 quality checks per team. Resolve all unknowns before scheduling. All and None indicate whether every pending record or zero pending records are confirmed as complete. The score uses fixed initial percentages. One week of waiting accrues for each team still below either floor when a week begins. The optimizer compares every full crew assignment from the remaining packet counts. Alphabetical ties preserve repeatability. A static inventory assumes a quality failure can be fixed without a new denominator.

## HW-04 • Change plan and stop rules

[Training roster](results/roster.csv) · [Readiness checkpoints](results/checkpoints.csv) · [Protected departments](results/coverage.csv)

One [night shift at C](../../readiness/HW-04/inputs/roster.csv) has no trained colleague. Elsewhere the evening and night shifts each have one trainer. The plan must protect the **same** departments after any single modeled absence, including loss of the reserve.

1. **Before training**, confirm candidate availability, release time and competency assessment for each proposed post. With one course and a night-capable on-call reserve, train C night. With a fixed reserve the chosen plan instead trains A evening, posts the reserve to A night and commits only A. Course and reserve posts are hypothetical, without personal identifiers.
2. **Before opening**, check each protected shift against the roster. A reserve counted at a fixed post cannot cover elsewhere. A standby reserve must be able to reach any eligible gap before it occurs. Require confirmation of availability, completed training and backup arrangements. A missing confirmation keeps the affected team on its previous schedule.
3. **At the attendance check**, simulate one loss at a time. With an on-call reserve and the C night course, any one missing trainer can be replaced. If the reserve is lost, the ordinary roster already covers all shifts. With night access disabled, C cannot withstand loss of its newly trained colleague. Delay any shift without coverage and repeat the check after a change or a second loss. Multiple simultaneous losses are outside the model.

Holding night eligibility and one course seat fixed, changing dispatch from fixed to on call increases guaranteed departments **from one to three** after replanning. Fixed dispatch needs six course seats to protect all three. With no night reserve, at most two departments can be protected at any course budget tested. The model assumes one candidate per eligible post, no travel time, no overlap with other duties and a perfect course pass. A roster does not demonstrate competence, retention or acceptability of a scheduling change.

## DH-04 • Who gets the next activation slot?

[Barriers register](results/barriers.csv) · [Phased rollout map](results/phases.csv) · [Fallback capacity comparison](results/rollout.csv)

The [network fixture](../../readiness/DH-04/inputs/network.csv) requires two local support staff and 95 successful checks per 100. Only C passes initially. Fix A’s connectivity in wave two and add support at B in wave three. Stress all three sites with three lost successes in wave two only. One activation or restart is allowed in each wave. C pauses in wave two while A still reaches 95 and starts. At wave three, B and C compete for one slot.

| Priority | Activations in waves 1–4 | Manual arrivals over five waves | Sum of closing backlogs at capacity 70 | Minimum capacity to clear by end |
| --- | --- | ---: | ---: | ---: |
| Largest manual batch | C, A, C, B | 180 | 20 | 36 |
| First starts before restarts | C, A, B, C | 230 | 40 | 46 |

Both reach all three sites in wave four and have zero backlog at the end. Each requires 90 tasks of capacity per wave to avoid **all** carryover. The sum of closing balances measures task-waves waiting. An offline task can contribute more than once. Wave zero denotes no loss in the control, and a zero in the oldest-open-wave field means no tasks remain. Old manual work remains queued after activation. With no loss, both priority rules send 90 tasks offline when A is repaired first. A passing site has met only the scripted support and connection gates. Validate actual availability, repeat checks, restart times, assisted alternatives and staffing before any interpretation about user access.

## Reproduction and boundaries

The [frozen design](design.md) and [input digests](inputs.sha256) precede calculation. [Full replay](results/controls.csv) matched all 800 prior rows, including 32 combined decisions, and 174 summary rows copied in three labs. [Separate checks](independent.py) compare schedules with capacity bounds on completion dates, count staffing needs analytically and enumerate manual service levels from zero through 140. [Ten tests](test_launch.py) include trace checks and byte reconstruction. The optional Node harness exercises all 124 interface settings through simulated elements. It does not verify browser layout, accessibility or learner performance. See [verification](verification.txt).

From this directory use Python 3.10+ with the standard library. Use an unused name for each additional rebuild.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
node check_view.js
```

These methods extend a shared teaching example. Validation of thresholds on unrelated departments, human reconstruction, permission for any operational data and a responsible decision owner remain open. No manuscript content, human approval, affiliation or personal performance is claimed.
