# Escalation pilots

Private synthetic administrative examples. [Frozen comparisons](design.md) and [input hashes](freeze.sha256) precede execution. All records, code and teaching text are AI-assisted. No human reconstruction, deployment, policy recommendation or patient outcomes. Three cases have independent clocks and do not share capacity.

Run locally in this directory with Python 3.9+ standard library. Choose an unused name. Exact byte tests compare all six outputs, with no seeds or external services.

```sh
python3 -B run.py replay
python3 -B -m unittest -v
diff -r results replay
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

## Data dictionary and walkthroughs
* [HQ-02](HQ-02/learn.md). Reports give unique ticket, opening minute, home unit and allowed elapsed minutes. Roster gives role, scope, start and end minutes and uninterrupted service duration. Read [assignments](results/HQ-02-trace.csv) alongside [outcomes](results/HQ-02.csv). Blank start and acceptance mark unassigned items. A returns and cover starts are absolute minutes. Lag is relative to opening. Check outstanding ownership at shift end.
* [PE-04](PE-04/learn.md). Complaints give case, unit, opening, service and elapsed budget in minutes. [Individual response](results/PE-04-trace.csv) records assigned desk, binary redirection, actual finish, elapsed and excess time. Change compares deadline status with unit-only. [Dashboard](results/PE-04.csv) counts first responses and active labor, excluding later follow-up and idle time.
* [HS-05](HS-05/learn.md). Backlogs and volumes give outstanding and incoming counts by week. Context records a scripted workload event, with zero bounds for control series. [Weekly ledger](results/HS-05-trace.csv) separates exceptions and binary decisions. [Review totals](results/HS-05.csv) count distinct series-weeks. Delay sums omit missed episodes. Compare sums only with matched detection denominators. Independent labels from actual board reviewers, intersite definitions and joint disruption data remain open for A07, G10 and G18.
