# Resource planning · Waiting before the measured clock

Private classroom simulations, 1 January 2027. [Design](design.md) and [inputs](freeze.sha256) were frozen locally before computing the comparisons. OR-02 and OR-03 use different synthetic populations. Neither example includes real samples, bookings or communication.

## OR-02 · When does a request start waiting?

**Six-minute release spacing reduced measured turnaround after reception release while increasing elapsed time from the original request.** With no temporary staff, average daily P95 went from 83.15 to 42.47 minutes on the release clock and from 83.15 to 89.72 on the request clock. The paired increase on the request clock was 6.57 minutes [5.43, 7.71]. Of 4,800 matched jobs, 2,758 finished later and only 27 of the original 240 longest-four positions retained the same job ID on the same day.

Each request originates at the supplied batch time plus its original jitter. Within each ten-request block the holding rule adds spacing times the zero-based position. This interpretation is conditional. If work starts only when released, an earlier request clock may be inappropriate. With six-minute spacing the average hidden hold is 27 minutes, ranging from 0 to 54. Adding 27 to a percentile would be wrong because individual holds differ.

| Spacing | No extra staff, release P95 | No extra staff, request P95 | Processing relief from minute 180, request P95 |
|---:|---:|---:|---:|
| 0 | 83.15 | 83.15 | 79.27 |
| 2 | 69.30 | 86.40 | 82.62 |
| 4 | 53.68 | 87.12 | 83.57 |
| 6 | 42.47 | 89.72 | 86.38 |

Every staffed setting reserves 120 consecutive minutes at one stage. Processing from 180 through 300 without added spacing gave the lowest observed mean request P95, 79.27 minutes. That server was busy for 62.20 minutes per day on average. Even in that setting 89 matched jobs finished later. No cost, qualification, real availability or service guarantee follows. The [40-setting table](results/OR-02.csv) uses spacing, stage and start minute as controls. A start of −1 indicates no extra server. Extra busy and finish are daily means. Longer counts and overlap are totals. Limits use paired daily differences against unchanged batches over 60 synthetic days with a normal correction across 39 contrasts. They quantify simulation variation only.

[Original control metrics](results/OR-02-controls.csv) · [daily clocks](results/lab_days.csv) · [day-one schedule](results/lab_example.csv) · [calculation](laboratory.py). A temporary server is identified by index 1 at reception or review, or 2 at processing. Jobs must finish inside the coverage window. No bypass is allowed.

## OR-03 · A reminder can leave too little processing time

At the 20% synthetic absence threshold, 453 of 2,400 scheduled bookings are absent and 111 of those lack a reachable channel. The example evaluates one reminder per eligible booking. No reminder changes attendance. At most three acknowledged openings per day can be replaced. The table shows the lead yielding the fewest empty slots, selecting the shorter lead on ties. Each desk works 09:00–17:00 for five days a week and needs 15 uninterrupted minutes per received response. Instant verification is a reference with no processing burden.

| Standby notice | Reply delay | Instant, best lead and empty/day | Mon–Fri, best lead and empty/day | Sun–Thu, best lead and empty/day |
|---:|---:|---:|---:|---:|
| 24 h | 0 h | 24 h, 4.60 | 72 h, 5.27 | 48 h, 4.75 |
| 48 h | 0 h | 48 h, 4.75 | 72 h, 5.72 | 72 h, 5.80 |
| 48 h | 6 h | 60 h, 5.23 | 72 h, 6.10 | 72 h, 5.80 |

A lead exactly equal to the notice requirement leaves zero review time. At a 48-hour lead and 48-hour notice, all 261 immediate replies miss the cutoff once 15 minutes of processing is necessary. At a 72-hour lead and zero reply delay the weekday desk sees only 174 replies. Of those, 37 miss the cutoff after processing and 27 more exceed daily standby capacity. This gives 110 replacements and 343 empty slots. The underlying response windows and calendar mapping are assumptions. Weekend coverage, holidays, actual response delays, consent, staffing expense and replacement attendance require independent evidence.

The [432-setting table](results/OR-03.csv) starts with absence threshold, notice hours, reply lag, calendar and reminder lead. Lead 0 is off. All outcome counts and busy minutes are totals except empty_per_day. No_reply counts reachable absences without an eligible response. A selected flag identifies the minimum within the first four controls. The ninety-six-hour notice comparisons include a new 120-hour candidate, so ties can differ from the original smaller grid. Queue dependence crosses service days. No independent-day interval is attached.

[Original control metrics](results/OR-03-controls.csv) · [daily counts](results/booking_days.csv) · [example response clocks](results/booking_example.csv) · [calculation](appointment.py). Times in the response example are minutes from the first Monday at midnight. Negative minutes fall in the prior week. Only risk 20, notice 48, immediate replies and leads 48, 60 and 72 appear in that trace.

## Reproduction

Start with the [two seven-step exercises](learn.md) and use the [answer key](answers.md) afterward. [Nine software checks](checks.txt) include independent dispatch by minute, exhaustive legal start times for the desk, tie and shift boundaries, and byte reproduction. The control calculations reproduce 480 original laboratory day rows, 640 job clocks, eight laboratory summaries, 2,700 booking day rows and 45 booking summaries. Independent human review remains open.

Use Python 3.14.7, standard library only, in this directory. The last command exports an optional fresh directory.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest -v
python3 -B run.py fresh
```
