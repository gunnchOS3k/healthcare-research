# Backup operations · Projects 94–96

Private administrative exercises, 1 January 2027. These are three independent fictional [continuity pilots](../../continuity/README.md). No real service, infrastructure, record, patient, disruption, security control or agreement was examined. No external action or scheduling change occurred.

[Original-input rehearsal kit](results/inputs.zip) · [Seven-stage guide](learn.md) · [Worked key](answers.md) · [Frozen design](design.md)

## HC-04 · When does an extra timely message cover a backup contract?

[Cost and delay comparison](costs.md) · [96 settings](results/HC-04.csv) · [320 hourly rows](results/hourly.csv)

Select profile, outage hours, backup link, dispatch order and lost backup hour. At six hours of surge demand with priority dispatch, losing the first hour of satellite capacity leaves $42 in illustrative net value. Losing the busiest hour instead leaves −$12 at the same $135 price. The labels describe synthetic contracts only. Cost per extra priority message is gross cost divided by incremental priority messages. The break-even value first credits ordinary gains. When priority gain is zero, both fields are blank.

## HC-05 · A buffer can fit every report and still miss the deadline

![Transmission and usable-report comparison](results/synchronization.svg)

[216 storage and retry comparisons](results/HC-05.csv) · [864 report dispositions](results/reports.csv)

Select buffer bytes, bytes per second, representation, interruption pattern and retry rule. M1 and M3 need aggregates. M2 and M4 require the original detail. At 1,800 bytes of storage and 120 bytes per second, mixed representation stores all four in 1,620 bytes. Restarting after a four-second interruption delivers three usable reports by second 260. Four isolated lost seconds deliver one. Both send 1,920 bytes. Resuming across interruptions delivers all four in both cases. Summary-only can transmit all four in 240 bytes yet satisfy just two tasks.

The deadline includes completions exactly at second 260. Sent bytes include discarded progress and unfinished work. Mean delay measures time from availability among usable completions only. Blank delay or bytes per usable report means none completed usefully. Compare counts alongside conditional means. No compression quality, withdrawal behavior or privacy guarantee is modeled.

## HG-03 · A changed slot needs fresh review

[Tabletop drill and recovery checklist](drill.md) · [96 choices](results/HG-03.csv) · [576 reconciliation decisions](results/reconciliation.csv)

Select unit, B availability, C edit minute, verifier count, ordering and cutoff. Zero edit means unchanged. With West, a delayed B record, C edited at minute six and two verifiers, eligibility-first review initially treats C as eligible before its record changes. Alphabetic review sees the change first. Both finish the initial pass at minute 12 and require a recheck. Three exceptions remain in either case after the recheck.

Initial end is the scheduled finish of first reviews. Checked end includes any changed slots returned for another review after the selected cutoff and remaining initial work. It is a workload projection. Current status uses the full snapshot for audit, including slots the reviewers have yet to see. Blank first status indicates unfinished review. A blank revision can also indicate an absent restored slot. Eligibility is limited to the mock review.

## Verification and open needs

[Controls](results/controls.csv) match all 460 earlier rows. [Eight tests](test_backup.py) independently verify queue arithmetic, the backup threshold, every transmission one byte at a time, ticket grouping, ordering, cutoff checks, input-only packaging, the plot, local links and a clean byte rebuild. See [recorded checks](checks.txt). The standard library and Python 3.9 or newer suffice. The final line is optional and requires a fresh folder name.

```sh
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py --output replay
```

E04 needs actual service demand, justified priorities, failure dependence, alternative contracts and local values. E01 and E02 need independent task-fidelity and interruption evidence plus retention and withdrawal testing. E05 requires authorized local decision roles and independent observations of reconciliation, exceptions and staffing. No practical approval or readiness follows from these cases.
