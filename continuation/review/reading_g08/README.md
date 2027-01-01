# G08 · When two replies leave ownership uncertain

[Technical design](design.md) · [reading record](sources.md) · [venue holds](routes.md) · [source digests](inputs.sha256) · [checks](checks.txt)

**The planned comparison holds up.** With simultaneous requests, FIFO service and a 30-minute fallback, moving from two to three workers per desk reduces the count of tasks without a timely named owner from three to two out of ten. The result survives a requirement to release a duplicate assignment within 15 minutes of its second reply, provided release is complete by the task deadline. Started backup work rises from 270 to 330 minutes across the two desks. These are occupied minutes, with no pay or feasibility comparison.

**A further increase changes the reading.** With four instead of three workers, the same 330 minutes of service produce more early duplicate replies. Counting only the earliest named reply gives two gaps under either plan. Requiring proof that competing responsibility was released produces four gaps with four workers versus two with three, at the assumed 15-minute turnaround. This exploratory contrast concerns evidence at the deadline. No request receipt, completion, worker identity, actual release or subsequent outcome was observed.

## Reconstruct the difference

1. Open the [ten tasks](../../coordination/SP-03/inputs/tasks.csv) and [480 logged routes](../care_coordination/results/transition_map.csv). Both transitions have independent clocks. Keep every task, including J8 with no backup and J7 with no timely acceptance. A named desk qualifies as a role under the original rule.
2. Filter to fallback 30, stagger 0 and fifo. With three workers J5 and J10 have primary acceptances at 70 and 60. Their backups reply at 95 and 75, after deadlines 75 and 60. These later replies need eventual attention but cannot retroactively change the deadline audit.
3. With four workers J5 has two responses at 70. A five-minute release qualifies at 75. Six minutes misses. J10's backup replies at 50, primary at 60, so only immediate release qualifies. Verify the two, three and four gap counts in [deadline results](results/deadlines.csv). Turnaround is hypothetical and consumes no simulated resources.
4. Inspect [all 36 adjacent staffing comparisons at each of six delays](results/adjacent.csv). At 15 minutes, 15 comparisons improve, 18 tie and three deteriorate. Two apparent improvements become ties. Three original ties deteriorate. No strict benefit-to-harm reversal occurs in the entire 216 comparisons. These are dependent settings on the same ten tasks.
5. In the [incomplete-record challenge](results/incomplete.csv), hide all primary replies at four workers, 15-minute release and the same FIFO setting. J1 loses its visible acceptance while J5 and J10 appear uncontested. The naive total falls from four to three despite three incorrect task classifications. The response schedule has not changed. Flag partial histories for review before crediting accountability.

## External evidence and scope

[Dalal’s reported margins](sources.md) admit [two different joint tables](results/joint.csv). Even equal intervention counts of 91 acknowledged and 91 acted upon allow either 90 or 91 matching tests. [Simpson’s reported attendance counts](sources.md) give 132/210 selected point-of-care visits versus 592/1,343 standard. To exceed the latter fraction across a hypothetical pool of 820 referrals, at least 230 of the remaining 610 would need to attend. [Assumptions and bounds](design.md) preclude interpreting this as an observed rate. Neither study supplies a local turnaround time.

The [G08 question](../dossiers/G08.md) concerns ownership. It differs from [E04 priority and spending](../backup_operations/costs.md), [F02 corrected workflow](../event_order/README.md) and [G06 journey failure](../decisions/questions.csv). No reusable joint patient key exists between [SP-03](../care_coordination/README.md), [SP-04 support staffing](../population_capacity/README.md), [HQ-04 transfer content](../../transfers/README.md) and [HQ-03 record reconciliation](../quality_denominators/README.md). Only SP-03 drives this replay. No separate-paper claim follows. Before a fresh assessment establish an actual accountability rule, log receipt, acceptance, release and independently verified action separately, predefine resource costs, include unseen cases and partial records, and adjudicate ambiguous histories with authorized human reviewers. No deployment or clinical guidance.

## Verify offline

From this folder with standard Python 3, choose a new directory name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py fresh
diff -r results fresh
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

The replay reconciles the five earlier no-contention controls and 50 task records, then the 48 desk summaries. Tests independently rebuild every desk shift minute by minute, check all six release assumptions against separate arithmetic, verify the printed-count calculations and compare regenerated files byte for byte. The freeze is local, after prior examples and before this computation. No original file was changed.
