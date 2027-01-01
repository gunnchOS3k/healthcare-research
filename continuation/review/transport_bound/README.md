# D02 • Can a fixed appointment tolerate a late start?

Private timing exercise • 1 January 2027 UTC • AI-assisted, pending independent human review.

**No complete route has been verified.** An address mismatch leaves both stop-to-service links unresolved. This is a test of what a planning team should check before considering an appointment window. Do not use these historical times for travel, booking or service guidance.

The [earlier screen](../../extensions/people/README.md) counted departures under each separate combination of travel and visit assumptions. It allowed the visit to begin when ready, permitted an unlimited wait and used any later listed return-direction time. The new question fixes an appointment, outbound row and return row **before** knowing either transfer time, the inbound delay or service duration. With a 90-minute idle limit on each side, one quarter-hour start survives the timing assumptions on each day. Allowing a start delay of up to five minutes eliminates every quarter-hour option. The remaining arithmetic is too fragile to establish practical accessibility.

## Evidence used and excluded

This offline check uses the [four retained timetable rows](../../extensions/people/itinerary.csv) and [prior source note](../../extensions/people/README.md) from 27 December 2026. The latter records stop and provider addresses of 7002 and 7224 W 400 N, respectively, and links to the previously inspected source pages. No fresh source retrieval, walk measurement, service confirmation, outreach or route verification occurred. A similar stop name cannot resolve that discrepancy.

All four historical B08201 area records and the 24 earlier timetable scenarios match their stored results and the timing exercise matches the [learning file](../../labs/PH-01/comparison.csv). The original PH-01 model used hypothetical destinations and aggregate tract weights. The [regional review](../community/README.md) and [G09 assessment](../dossiers/G09.md) describe their overlap. This extension applies no tract household weights to a single timetable. Its unit is a candidate timing arrangement. It does not estimate a number of riders, accessible households, clinic capacity or demand. The [D02 disposition](../dossiers/D02.md) remains open.

## What was fixed in advance

The [design](design.md) and [digests](design.sha256) record the input state before the new test. Opening and closing windows are carried forward solely as scenario constraints. The earlier record describes intake hours and does not establish that a fixed appointment could be offered, that check-in can start when modeled or that closing means visits must end.

| Condition | Main value |
| --- | --- |
| Nominal starts | Every 15 minutes aligned to midnight |
| Opening and closing in local minutes | Tuesday 540–840 and Wednesday 540–1020 |
| Check-in and return boarding | 10 minutes each |
| Added inbound delay | 0–30 minutes |
| Transfer to site and transfer back | Independently 5–30 minutes each, conditional on both being usable |
| Service duration | 120–180 minutes |
| Delay from nominal to actual service start | Zero in the main test, up to 5, 15 or 30 minutes in stress cases |
| Idle time | At most 90 minutes separately before service and before return boarding, excluding required check-in and boarding buffers |

Use every whole minute in each range and allow every combination. There are no probability weights or empirical estimates of delay frequency. Waiting before opening counts against the first limit. The model implicitly allows a safe place to wait and treats the return time as fixed. Both assumptions require verification. A separate branch with an unusable transfer in either direction admits no arrangements. The actual state of the links is unknown.

## Results and implications

| Timing assumptions, quarter-hour grid | Tuesday starts | Wednesday starts | Shared starts |
| --- | ---: | ---: | ---: |
| Fastest transfers, no delay, two-hour visit, 90-minute cap | 2 | 4 | 2 |
| Full timing range, 60-minute cap | 0 | 0 | 0 |
| Full timing range, 90-minute cap | 1 | 1 | 1 |
| Full timing range, 120-minute cap | 1 | 1 | 1 |
| Full timing range, 180-minute cap | 7 | 13 | 7 |
| Full timing range, unrestricted idle time | 8 | 16 | 8 |
| Full timing range, 90-minute cap, up to five minutes of late start | 0 | 0 | 0 |
| Full timing range, 90-minute cap, third return row unavailable | 0 | 0 | 0 |
| Either transfer unusable | 0 | 0 | 0 |

The main arrangement uses outbound row 2 and return-direction row 3. Its nominal minute is 660. Without rounding to the appointment grid, feasible starts span 657–660 Tuesday and 657–662 Wednesday. The lower limit comes from the wait before return. The upper limit comes from Tuesday closing or Wednesday boarding. At minute 660 the longest modeled visit ends exactly at Tuesday closing. Only two minutes remain beyond the return boarding allowance under the slowest visit and final transfer. With five minutes of potential late start Tuesday has no feasible minute and Wednesday retains only minute 657. A five-minute grid misses that value too.

The lowest cap for a quarter-hour start is 87 minutes in the main case and 143 with up to five minutes of late start, on either day. The latter requires a different outbound row. If every minute were available under that five-minute stress, the respective minima would be 92 and 90. A narrow timing window can disappear through administrative rounding alone. These are required limits under the exercise assumptions, not suggested waiting standards. Removing any single return row except row 3 preserves the main grid count. No fallback at another listed time meets the same constraints after row 3 is removed.

**Verification priority.** First determine whether the physical connections exist in both directions and whether the scheduled service permits this appointment structure. If verified, examine the third return row, earliest permissible check-in, actual completion rules and reported start delays. Without those facts, choosing a nominal slot or adding a shuttle based on this calculation would be premature.

## How the interval test works

Let s denote nominal minute, o the listed outbound stop time, b the return-direction stop time, c closing, e the maximum start delay and W the idle limit. Times are integers. The earliest arrival is o + 5 and the latest is o + 60. The shortest visit and return transfer together take 125 minutes. The longest take 210. Include each required 10-minute buffer separately. A fixed pair passes exactly on the inclusive interval

```
lower = max(540 + 10, o + 60 + 10, b − 120 − 5 − 10 − W)
upper = min(c − e − 180, b − e − 180 − 30 − 10, o + 5 + 10 + W − e)
```

Drop the final term on each line when idle time is unrestricted. A lower value above the upper value means no feasible start. Every restriction is monotone in its own timing inputs. The latest arrival tests readiness, the earliest arrival and latest start test pre-service waiting, and the earliest and latest completions test return waiting and boarding. Violating an endpoint has an admissible witness. Passing all endpoints covers the full timing set. This logic does not require different extremes to occur on the same trip.

For a given feasible unrestricted start, the smallest common cap is the larger of the two maximum idle times. Search every allowed grid value across all pairs. Break equal minima by earliest start, then ascending outbound and return IDs. The [worked lesson](exercise.md) shows the arithmetic.

## Offline replay and audit

From this folder, run Python 3.10 or later with its standard library. The default commands only read local files.

```sh
shasum -a 256 -c design.sha256
shasum -a 256 -c audit.sha256
python3 -B timing.py
python3 -B independent.py
python3 -B -m unittest discover -v
```

To save a separate run once, use `python3 -B timing.py --new repeat`. Existing output directories are protected. Preserve older study files in their original paths. [Verification record](verification.txt) contains the local results.

* [Scenario summaries](tables/settings.csv) distinguish unique starts from distinct start-and-pair plans. Day both is an intersection. Never sum it with the weekday counts. The first and last fields are extrema and may have gaps. Omitted return zero means no removal. The label none for max_idle removes that constraint. The verified_routes field is held at zero to preserve the evidence boundary.
* [Pair windows](tables/windows.csv) preserve empty intervals and identify the binding lower and upper requirements for every full-range setting. [Minimum wait](tables/minimum_wait.csv) gives the least common cap, the earliest tied start and row IDs. All times use local minutes after midnight.
* The [interval implementation](timing.py) is checked by a [separate minute enumeration](independent.py) that reads the timetable directly. It generates all arrival, finish and return-ready offsets using integer sets, retaining a single copy of each equal offset. For each nominal minute it checks the events and records the maximum required idle limit. It matched 640 pair windows, 32 minimum-cap calculations and 258 summary rows. [Eight tests](test_timing.py) cover failures, ties, monotonicity, equality and byte reproduction. This is computational agreement. An independent human reconstruction is outstanding.

## Unresolved review

An authorized reviewer would need a dated service calendar, a verified intake location, accessible transfer paths, actual origin access and final return destination, accommodation and boarding rules, observed waiting and delay data, appointment availability, capacity and a justified maximum wait. Return cancellations here remove one return-direction row only. Correlated vehicle failures and network substitutions remain untested. The choice of route, study days and parameter ranges limits transportability. No physical travel, healthcare access, use, equity or causal effect was measured. The original publication, authorship, AI disclosure and consolidation questions remain open.
