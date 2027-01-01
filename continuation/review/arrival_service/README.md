# Service delays and missing timestamps

Two separate, private exercises. The service queue and unit scorecards use unrelated fictional records. They have no shared people, staffing or cost model.

[Try the hand exercises](lesson.md) · [Check the answers](answers.md) · [Inspect the frozen design](design.md)

## HA-02 · Can the extra desk finish before its shift ends?

**The timing choice changes when tasks take longer.** To select one four-hour relief shift for all nine demand patterns, first minimize the worst priority 95th percentile, then the worst routine percentile, then the worst total wait. With fixed class priority, a 60-minute relief task favors hour 2. A 75-minute task favors hour 3. The scenarios cover the original pattern and eight possible hours for a two-task priority burst. The maxima can occur on different patterns.

Hold the burst at hour 4 and start relief at hour 3 each day. Both versions fund 48 relief hours for $1,920 over 12 days and cover the same 196 requests. Changing service time alone produces these outcomes.

| Relief minutes per task | Total wait, min | Routine P95, min | Priority P95, min | Unfinished at close | Base minutes beyond close |
|---|---:|---:|---:|---:|---:|
| 60 | 28,620 | 540 | 120 | 65 | 3,900 |
| 75 | 34,395 | 600 | 120 | 77 | 4,620 |

At 60 minutes per task, moving the oldest routine request ahead once it waits two hours changes neither total wait nor work remaining at close in this example. Routine P95 falls from 540 to 240 minutes. Priority P95 rises from 120 to 480. The number waiting over two hours falls from 75 to 22 for routine work and rises from zero to 40 for priority work. Promotion is a dispatch rule. It cannot guarantee a service deadline.

[297 decisions](results/HA-02.csv) · [12 fixed timing comparisons](results/timings.csv) · [57,420 task events](results/events.csv) · [Source counts](../../accessflow/HA-02/inputs/days.csv)

The first four decision fields specify burst hour, promotion threshold, relief duration per task and start hour. None means no burst or no relief as indicated. Zero service minutes is a marker for no relief. Arrival hours run from 0 through 7. Wait ends at service start. The nearest-rank percentile pools tasks over all 12 days. Counts over two hours exclude tasks at exactly 120 minutes. Unfinished includes any job ending strictly after minute 480. Starts after cut counts starts at or after 480. Overall wait savings use no relief at the same burst and promotion. Overtime records elapsed base work only, with no assumed price. The pilot assumes independent days, no breaks, fixed durations and a base desk that clears the entire queue. The labels describe administrative work and cannot establish clinical priority or appropriate staffing.

## HA-05 · Can a pooled audit identify the leading unit?

**The answer depends on what the recovered count covers.** Suppose only the number K of unknown records eventually classified timely is available. Units A and B have 44 unresolved records in total. Including C increases this to 74. The result below uses equal simple and complex weights and counts all tasks in the denominator. Every K is hypothetical.

| Report covers | K | Smallest A minus B gap, points | Largest gap, points | Supported conclusion |
|---|---:|---:|---:|---|
| A and B | 29 | −10.535714 | +0.111607 | Either unit can lead |
| A and B | 30 | −10.392857 | −0.044643 | B must lead |
| A, B and C | 30 | −11.678571 | +1.049107 | Either unit can lead |

At equal weights the A and B report leaves the order open for K from 16 through 29. With C included, the open interval of integer counts extends from 16 through 59 inclusive. C can absorb up to 30 outcomes without changing the A minus B comparison. Elsewhere in those two scenarios B leads for every compatible allocation. No tested setting has an exactly attainable tie. A change in sign across hypothetical integer assignments need not include equality.

[360 comparisons](results/HA-05.csv) · [720 attaining allocations](results/allocations.csv) · [Source unit counts](../../accessflow/HA-05/inputs/units.csv)

Read scope, simple percentage and recovered timely total first. Each unknown converted from late to timely changes the gap by its signed class weight divided by that class's task count. To maximize the gap, fill assignments in descending order of that change until K is exhausted. Reverse the order for the minimum. An exchange moving a timely outcome from a smaller coefficient to an available larger one increases the objective, establishing sharp bounds. The saved examples are possible allocations only. A separate count search checks exact ties. These are logical ranges under stipulated counts, with no sampling model, actual audit results, evidence about employee performance or justification for financial rewards.

## Reproduction

[Timestamp](frozen.txt) and [source fingerprints](inputs.sha256) precede the analysis. The [pilot checks](results/controls.csv) match all 12 prior queue summaries, 144 daily rows, 2,208 event rows and 72 unit scorecards. The [five tests](checks.txt) independently replay each queue on 15-minute ticks, search integer allocations using common denominators and compare exact output bytes in a clean directory. The checks share inputs and a developer. Independent human review remains outstanding.

From this directory use Python 3.9 or later with the standard library. Use a new directory for a retained replay.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```
