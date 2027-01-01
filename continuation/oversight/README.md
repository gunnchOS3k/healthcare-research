# Fictional briefing oversight
AI-assisted design, coding and guides. The [locked tabletop](design.md) evaluates deliberately planted discrepancies, preset reviewer cards and an independent administrative log. No live assistant, human review, production data or estimated accuracy. B04 needs independent labels and a separately authorized comparison of real review effort. B05 forecast quality does not follow from this exercise.

From this folder use Python 3.9+ standard library with a fresh destination.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

- [AI-04](AI-04/learn.md). Brief ID identifies a synthetic area-month row. Scheduled and late count bookings. Scope is a required qualification. Review means escalation for administrative discussion. [Error log](results/AI-04-trace.csv) records field mismatches and binary row status. Inspect source figures, context and recalculated recommendation separately.
- [AI-05](AI-05/learn.md). Byte-identical copies of source and brief rows allow independent use. Cards simulate first, peer and specialist judgments. High priority is predefined. [Routing log](results/AI-05-trace.csv) records whether a second reader was engaged, disagreement, final hold and escape. Retain the original card, compare to source, route disagreement to a designated resolver and record the reason before changing an outcome. No personal action is recorded.
- [HG-05](HG-05/learn.md). Period history binds snapshots and builds to the fictional authorized version. Decisions list roles and dispositions. [Trace](results/HG-05-trace.csv) reports independent gaps with cumulative pass status. Secondary review and time fields in the blank exercise are prospective. IDs may be compared across the three examples, but the decision ledger does not implement any particular review policy.
