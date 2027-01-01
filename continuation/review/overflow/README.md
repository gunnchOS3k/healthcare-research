# OR-01 · When a second recovery bed is available only once

Private fictional service-planning lesson. In 200 pairs of daily lists, allowing one extra transfer each day reduced unresolved bookings from 414 to 191 of 1,995. Room overtime rose by 1,198 minutes. Reserving that second bed from minute 240 to minute 360 increased the unresolved count from 191 to 332. These comparisons hold the booking buffer at 15 minutes and cleaning time at 10 minutes.

## Count work and time separately

| Second bed rule | Deferral events | Distinct bookings deferred | Still unresolved | Room overtime, min | Blocked, min | Cleaning, min | Recovery bed-minutes after 480 |
|---|---:|---:|---:|---:|---:|---:|---:|
| None | 645 | 643 | 414 | 4,324 | 36,363 | 15,810 | 36,241 |
| One use per day | 307 | 307 | 191 | 5,522 | 15,605 | 18,040 | 37,963 |
| One use with reservation | 527 | 527 | 332 | 1,271 | 22,926 | 16,630 | 36,189 |
| Repeated use with reservation | 511 | 511 | 320 | 970 | 21,771 | 16,750 | 36,416 |
| Repeated use without reservation | 194 | 194 | 118 | 1,199 | 540 | 18,770 | 36,536 |

A deferral is a failed attempt. Each deferred day-one booking returns at the front of day two. With one ordinary bed, 231 day-one attempts fail. Two fail again on day two and 412 new day-two bookings fail. Therefore 231 + 2 + 412 = 645 deferrals, 643 distinct bookings ever deferred and 414 still unresolved. The other 1,581 original bookings finish their procedures. Cleaning uses 1,581 × 10 = 15,810 room-minutes. Recovery starts at transfer and runs concurrently with cleaning. Recovery extending beyond the end of regular hours contributes bed-minutes separately. Do not add it to room overtime or count it as a failed booking.

**Compare the objectives.** With one overflow use and 10-minute cleaning, a 15-minute buffer leaves 191 unresolved versus 197 at a 10-minute buffer. However, the shorter buffer uses 4,276 overtime minutes versus 5,522 and produces 315 deferrals versus 307. Under the older teaching score, overtime plus 60 per failed attempt, the shorter buffer scores 23,176 versus 23,942 before dividing by the same 1,995 bookings. At 20 minutes of cleaning, both rules select the 15-minute buffer and 246 bookings remain unresolved. This is a ranking within the six supplied buffers. It does not assign a real value to a booking, resource or reservation.

## Why a tighter limit can sometimes help

Compare the two single-use rules under the same 15-minute buffer and 10-minute cleaning. Protecting the interval left more bookings unresolved in 131 paired lists, the same count in 62 and fewer in seven. The immediate transfer rule can spend an opportunity too early. This does not show that less capacity is inherently beneficial.

[Pair 15](results/illustration.csv) was selected **after** inspecting the results as the first example with fewer unresolved bookings under the reservation. Day 29 has the same two deferrals in both policies. Both return on day 30.

1. Locate booking 29.6 on day 30. Its procedure ends at 163. Without a reservation the second bed takes it immediately through 277, using the day's single extra transfer. With a reservation, the interval would cross 240. The first bed opens at 169 and accepts it instead.
2. Locate booking 30.2. Without the reservation it finishes at 345 and waits for the first bed until 429. Cleaning ends at 439. With the reservation it finishes at 353 and takes the unused second bed at 360. Cleaning ends at 370.
3. Predict what happens to booking 30.3, planned at 380. The cutoff is 410 and allowable delay is 45 minutes. Which policy leaves fewer unresolved? What is the additional overtime? Explain what the count alone conceals.

<details>
<summary>Answer and boundary check</summary>

The first schedule offers 439, beyond the cutoff, so booking 30.3 cannot start. The second starts it at 380. Its 101-minute procedure ends at 481 and cleaning ends at 491, yielding 11 minutes of room overtime. The protected rule leaves two unresolved instead of three and the pair’s recovery time after hour eight increases from 118 to 270 bed-minutes. A second-bed interval ending exactly at 240 or beginning exactly at 360 is allowed. Extending a 180–240 stay by one minute removes that option.

</details>

## Reproduction and limits

The [frozen local design](design.md), [timestamp](frozen.txt) and [input fingerprints](inputs.sha256) precede the run. [Source OR-01](../../../projects/OR-01/README.md) and [the prior two-day extension](../../extensions/ops/README.md) are read-only. [Checks](checks.txt) cover 7,200 historical daily rows, 216 historical first-day events, counts and scores for 24 earlier paired settings, independent minute-by-minute bed searches and exact replay. The interval estimates in the older extension were outside this control.

* [All 60 settings](results/totals.csv) and [20 choices](results/choices.csv) show the two cleaning times, six buffers and five access policies. The primary outcome is unresolved original bookings. The surrogate uses deferral events.
* [12,000 matched pair rows](results/pairs.csv) and [policy differences](results/differences.csv) use access minus comparator at a common cleaning time and buffer. Fewer, same and more count pairs by their unresolved totals. No probability weights.
* [First pair traces](results/trace.csv) show every attempted booking across all settings. Visit is the original day and position separated by a dot. Planned position resets after rebooking. All times are minutes from that day's opening.
* [Historical control summary](results/controls.csv) and [tests](test_overflow.py) document the checks. The illustration is the only added post-run selection.

Use Python 3.9 or newer from this directory. Choose an unused output directory.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

This model reserves time without simulating an emergency list. It excludes staff constraints, prices, priority, transfer staffing and further rebooking. It has a short horizon, a fixed transfer rule and synthetic duration pairs. It cannot determine a real scheduling policy, quantify emergency benefits or establish agreement with an external study. Human and empirical checks remain outstanding.
