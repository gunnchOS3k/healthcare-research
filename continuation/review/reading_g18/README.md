# G18 • Will service start on arrival?

[Attempt first](Practice.zip) · [Design](design.md) · [Reading notes](sources.md) · [Publisher checks](routes.md) · [All schedules](schedules.csv) · [Trace](example.csv)

A fictional receiving desk reports a free slot, yet the service would run into a staffing gap. Rejecting the apparent opening protects the transfer promise. It also increases total waiting in this example. The original [OR-05 exercise](../../labs/OR-05/lesson.md) asks whether going elsewhere could beat a local queue. This stricter exercise asks if service can begin on arrival.

## Key to the first attempt

**Keep requests in file order.** With B closed from hour 3 through just before 6, request 2 could start locally at hour 3. A vehicle could arrive at B at hour 1. Its three-hour service would occupy hours 1, 2 and 3. B cannot do that without interruption. A message reporting physical vacancy alone sends it anyway. Service starts at 6. That moves later A jobs forward at the expense of B. The mapped rule checks the entire interval and keeps request 2 local.

| Scenario | A wait | B wait | Combined hours | Transfers | Broken promises |
|---|---:|---:|---:|---:|---:|
| Gap, local | 35 | 13 | 48 | 0 | 0 |
| Gap, physical | 23 | 22 | 45 | 1 | 1 |
| Gap, mapped or confirmed | 35 | 13 | 48 | 0 | 0 |
| No gap, local | 35 | 1 | 36 | 0 | 0 |
| No gap, mapped | 12 | 13 | 25 | 2 | 1 |
| No gap, confirmed | 18 | 7 | 25 | 1 | 0 |

**Check the message time.** Remove the gap. In the mapped run, B reserves hours 4–8 for request 4 at hour 2. Its report arrives at hour 4. When A decides on request 5 at hour 3, the last visible reservation ends at 4. It sends for arrival at 4 instead of starting locally at 5. Actual service begins at 8. Live confirmation declines this trip and a later offer for request 10. Combined waiting remains at 25 hours while six hours change hands. Perfect confirmations are an assumed benchmark.

## Distinguish a message test from a policy change

- Reinterpret the **same** 338 dispatches across 312 physical-rule schedules. Of 185 broken promises, 96 involved a staffing conflict and 122 a hidden reservation. Subtract 33 overlaps. The mapping flags all 96 conflicts, removes no valid promise and leaves 89 reservation failures on those same messages.
- **Rerun** from the first job with the mapping in place. Earlier decisions alter later queues. Now there are 277 dispatches and 117 broken promises. Total wait falls in 45 schedules, rises in 37 and ties in 230. Do not carry 89 over to the rerun.
- No gap produced 13 failures under both physical and mapped rules across 24 settings. Across 96 settings at each gap length, the counts were 52 versus 40 at one hour, 59 versus 36 at three hours and 61 versus 28 at five. These unweighted counts reuse the same ten requests.
- Costless confirmation runs 395 checks, allowing 162 trips. Adding one hour after each initial positive screen produces 445 checks and 110 trips. Both eliminate broken promises by construction. In the slower policy a check reserves the decision order and adds the full hour to the tentative departure, including when the vehicle is busy. It keeps local priority and learns nothing from future requests. A real queue may allow neither assumption.

## Rebuild and defend

From this folder run `python3 -B offers.py`, `python3 -B practice.py` and `python3 -B -m unittest discover -v`. Check [input hashes](inputs.sha256) and [output hashes](proof.sha256). An alternate reconstruction uses occupied hour sets and appointment lists. It compares 15,600 decisions and separately reproduces 480 earlier local and reported decisions. The original confirm rule was different. It remains outside that 480.

In schedules.csv, gap_h gives the first unstaffed hour and length_h its duration. A and B count by **origin**. In example.csv first_eta precedes any verification delay, departed includes that delay and wait runs from request to service. Blank means inapplicable. The decoder rejects missing or incompatible fields in tests. Actual user recovery from a missing message remains untested.

**Defense.** Why should a committee ask for all requests alongside promises kept? Suppressing all transfers yields zero failures. It also discards valid gains. Compare the origin burdens, travel and hidden bookings before drawing a conclusion. Require independently timed message delivery, staffing and actual acceptance, suitable permissions and human review. The two simplified encodings and one-slot model cannot certify a hospital interface or support patient transport.
