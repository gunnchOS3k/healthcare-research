# Service lifecycle · Projects 57, 59 and 60

Private exploratory simulations, 1 January 2027. These extend three distinct [rollout exercises](../../rollout/README.md). They share no records or staff. No deployment, testing, institutional decisions or approvals occurred. Begin with the [input-only practice archive](results/inputs.zip) and [seven-stage guide](learn.md). The [solutions](answers.md) remain separate.

## DH-03 · A backlog the dashboard misses

[Staffing calculator and plot](staffing.md) · [96 choices](results/DH-03.csv) · [Daily counts](results/daily.csv) · [Minimum relief](results/minimum.csv)

At six minutes per report, two days offline and seven relief shifts, both visible queues end empty. The unmatched feed leaves 41 of 1,380 unreviewed. Restoring and matching all 41 takes 41 extra processing slots. The reconciled queue first clears in five connected days and later has nine positive closes. Both calendars supply 1,410 net relief minutes.

Select review minutes, outage days, feed and shift count. Relief dates are calendar days from one. Visible means the tracked queue, including retained records during downtime. Actual pending also counts missing reports. Report-days sum actual pending across closes. Clearance is measured in connected days from reconnection. A value of −1 means no clearance, no opportunity to assess later counts, or no completed wait where applicable. Compare relief minutes as well as counts because the optimizer may choose different days. These examples require empirical retention, handling-time and competing-task evidence before wider interpretation.

## DH-05 · Documented ownership and available review time

[Requirements and milestones](milestones.md) · [64 schedules](results/DH-05.csv) · [Feature matrix](results/matrix.csv) · [Assignments](results/assignments.csv)

With both repair batches, a day-30 limit and six units per role per checkpoint, all six features have owners and defined checks. Five fit the owner-only schedule. All six fit the same total capacity with pooled execution. The specific pooled order delegates 27 of 47 cases.

Select ownership patch, verification patch, day limit, per-role capacity and routing. Minimum capacity uses only eligible features. Capacity misses exclude documentary deficiencies. Total open includes both. A blank last day means no scheduled cases for that feature. Any real interpretation requires qualifications, permissions, script replay, effort per case and sign-off time. Delegation is a scenario assumption.

## RA-05 · The evidence window can miss the agenda

[Prototype dossier and checklist](dossier.md) · [54 calendars](results/RA-05.csv) · [Intervals](results/windows.csv) · [Daily ledger](results/calendar.csv) · [Boundary records](results/dossier.csv)

At 30 days of validity and same-day filing, two of 11 weekly meetings qualify on the meeting date. Neither qualifies when the same packet must remain current for another week. No future file can fill a gap at packet closure.

Select validity days, filing lead, required follow-up horizon and meeting cadence. Eligible days counts all qualifying dates independent of cadence. Eligible meetings counts only dates on the agenda. Date only keeps the same lead and uses a zero horizon. First and last dates of −1 indicate no eligible meeting. A missing interval row means no eligible days. The simulated screen establishes no actual rights, ethics review, independent supervision, resource commitment or study authorization. Comparable bids, ongoing support and retirement costs remain absent for G12.

## Reproduce privately

The [design](design.md) and [fingerprints](freeze.sha256) precede the follow-ups. [Control reconciliation](results/controls.csv) covers all 564 earlier summary and detail rows. The [ten tests](test_service.py) include independent enumeration of 1,536 shift calendars, reverse scheduling of feature cases, intersections of evidence intervals, invalid record checks, exact archive contents and a clean byte rebuild. See [recorded checks](checks.txt). The archive contains only five unchanged synthetic CSV inputs.

Use Python 3.9 or newer with the standard library from this directory. Use an unused name for an optional separate rebuild.

```sh
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py --output replay
```

No sampling intervals or external effects are claimed. The programs implement invented rules. No human learner performance, operational recommendation or publication status is recorded.
