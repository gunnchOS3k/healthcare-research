# Decision memo · Review cadence for a mock motion laboratory

**To the fictional research operations lead**

**Test two-minute review next.** Keep the 95% packet cutoff fixed while comparing schedules. Under an illustrative 45-second setup, two-minute review uses 22.5 fewer active minutes per hour than immediate review. It leaves only 15 seconds of margin against our fictional three-minute completion limit in the six-minute loss burst. This is a narrow margin worth testing.

| Policy during the burst | Reviews | Active minutes | Worst held delay | Held over 180 seconds |
| --- | ---: | ---: | ---: | ---: |
| Each minute | 60 | 52.5 | 150 seconds | 0% |
| Every two minutes | 30 | 30 | 165 seconds | 0% |
| Every four minutes | 15 | 18.75 | 345 seconds | 70.83% |

[Replayed results](../../../projects/DH-01/results/summary.csv) cover every clock offset. The three options hold exactly six windows each. Four-minute grouping is the cheapest in staff time here but misses the administrative target. If setup takes no time, all three schedules need 7.5 active minutes. In that case review each minute for lower average delay.

## What to test before moving forward

1. **Set the contract.** The analyst defines expected minute positions, units, clock origin, packet threshold and the reason for a hold. The engineer supplies an independent expected schedule. Reconcile missing rows before summarizing.
2. **Run a tabletop test.** A coordinator follows the [clock detail](../../../projects/DH-01/results/burst.csv) for the first eight minutes of each policy. Label setup time, inspection time, delay and active work separately. Report any ambiguous status.
3. **Add stress.** The engineer shifts loss timing, adds a second stream and tests a staff interruption in a separate experiment. The analyst reports the attempted cases, missing-window denominator and every late completion. Those extra scenarios have not been tested in the present model.
4. **Apply the decision rule.** Pause a mock import for invalid packet counts, unresolved time order or missing scheduling metadata. Preserve a gap as missing. Recheck a batch if any held slot misses the target. Revert to a smaller batch or revisit staffing if replay no longer meets the assumed limit.
5. **Request an independent review.** A reviewer reproduces a trace and challenges the 180-second target. A separate review would be needed before measuring real staff time, collecting wearable data or integrating with any operational system.

Do not trade data quality for a better workload metric. A 90% cutoff marks a 55-packet minute acceptable. The additional five packets are still absent.
