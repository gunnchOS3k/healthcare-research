# Two administrative pilots

These fictional exercises expand the short HQ-04 and DH-02 examples with new inputs. They do not describe an actual transfer or a procurement. All data, tests, analysis and instructional materials are AI-assisted. Independent human reconstruction and review remain open. [Locked design](design.md) and [hashes](freeze.sha256) precede execution. Exhaustive scenarios use Python 3.9+ standard library with no random draws.

From this directory use a new output name.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

## HQ-04 • [Lesson](HQ-04/learn.md) and [board brief](HQ-04/memo.md)

[Register](HQ-04/inputs/register.csv) gives task, fictional language code, deadline and one receiving role per unit for each case. [Events](HQ-04/inputs/events.csv) gives destination B then C, minute received, transmitted fields and acknowledgment minute. Times are absolute minutes from the same origin. A blank is missing and + joins multiple roles. Use the [blank form](HQ-04/inputs/form.csv) once per transfer. Read back the reported fields, preserve exceptions and record disposition separately. Decision minute equals acknowledgment plus review time when available. No repaired values are fed into the next observed leg.

[Audit](results/handoff-audit.csv) records gaps, conflicts, cutoff and binary checks per event. Prior pass is initialized to one. [Summary](results/HQ-04.csv) counts legs and chains separately. Invalid legs reflect full verification under the same time charge. False clearance counts accepted chains with any invalid leg. Delay losses compare genuine eligibility with instant checking. Testing 18 and 19 minutes after the original run exposed a boundary for T1 beyond the frozen range. This exercise does not establish task completion for G08. An independent owner roster, acknowledgment source and correction workload are still needed.

## DH-02 • [Lesson](DH-02/learn.md) and [board brief](DH-02/memo.md)

[Bids](DH-02/inputs/bids.csv) contain nominal USD for start, annual fee, annual maintenance and exit, plus scripted success and attempt counts. [Evidence](DH-02/inputs/evidence.csv) records vendor promise, fictional document identifier, inspection status and age in days. Zero age with no document is ineligible. [Audit](results/bid-audit.csv) displays documentary failures, present costs and score components even for excluded offers. [Summary](results/DH-02.csv) displays both selections. Hold uses −1 points and zero selected cost as sentinels. The 120000 normalization scale is an assumed anchor and can change the result. Audit distinct criteria and actual usability before applying G12. A05 separately considers adoption and return. No transaction, endorsement or real vendor inspection.
