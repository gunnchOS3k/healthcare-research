# Worked reconstruction · Instructor key

## HC-04

1. The six surge batches contain 2, 4, 19, 10, 7 and 18 messages. Losing hour three removes capacity during the largest batch.
2. With no backup, waits are six to one hours in descending order. Only the final 18 are timely. The weighted sum is 170 hours across 60 messages.
3. Hour three has seven priority messages. A functioning satellite could serve these seven and one ordinary message that hour. Current-first dispatch uses spare slots on older work.
4. Losing the first hour gives 45 timely, including 16 incremental priority and 11 incremental ordinary. Losing hour three gives 39 timely, ten incremental priority and 11 incremental ordinary.
5. Each contract costs $135. The illustrative balances are $42 and −$12. The corresponding priority break-even values are $6.375 and $10.20. Retain precision until the final comparison.
6. The relay under peak loss adds ten timely priority and four ordinary messages, for 32 total timely. Its balance is $72. Mean wait rises to 2.2 hours from 2.0 for satellite. Losing the last satellite hour alone leaves timely delivery unchanged because restoration immediately clears the batch.
7. Longer delays and fewer ordinary messages may matter. The local meaning and value of priority, costs, demand and joint availability need independent justification.

[Compare the complete worksheet](costs.md)

## HC-05

1. Storage and delivery are distinct conditions. The mixed sizes are 60, 900, 60 and 600 bytes.
2. At 1,800 bytes, mixed retains 1,620 and summaries retain 240. Raw retains M1 through M3 for 1,800 and skips M4.
3. Sixteen available seconds at 120 bytes per second permit at most 1,920 bytes. Before the burst, M1 completes and M2 has received 420 bytes.
4. Restart loses those 420 bytes. M2 and M3 then complete, and M4 receives 480. Completed payload 1,020 plus 420 lost plus 480 partial equals 1,920. Three tasks are usable.
5. Separated interruptions waste 60 + 480 + 480 + 480 = 1,500 bytes of M2. It ends with 360 partial bytes. Only M1 completes. The queue prevents M3 and M4 from starting.
6. Resume delivers all four using 1,620 bytes. Average delay is 100.625 seconds under the burst and 99.625 under separated losses. A conditional average can omit failures altogether.
7. M2 and M4 need detail, so their summary transfers cannot support the specified tasks. Validate the actual representation and completion requirement independently.

[Check the trade-off plot](results/synchronization.svg)

## HG-03

1. Tickets 2 and 3 repeat the same B cancellation. D has two distinct requests. Eight tickets yield seven distinct requests and six slot decisions.
2. Initial eligible-first order for West with B absent is A, C, E, B, D, F.
3. A and C complete at four, E and B at eight, D and F at 12. B appears in time for its check. C changes after it was reviewed.
4. Three slots are currently eligible, two current exceptions and one changed. None remain unreviewed. One recheck takes the projected log to minute 16.
5. Alphabetic order sees B absent and C at revision two. Two current eligible slots, three exceptions and one changed remain. B needs another review. The earlier apparent eligibility for C occurs only in the eligible-first ordering.
6. One reviewer finishes A, B and C by minute 12. D, E and F are pending. The six initial checks require 24 minutes.
7. For West, C has a mismatched revision, D conflicting requests and F no matching restored slot. None is resolved just by reviewing it. Authoritative evidence and accountable decisions remain necessary.

[Compare the recovery checklist](drill.md)
