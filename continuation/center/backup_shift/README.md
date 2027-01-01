# One missed evening • academic center

[Choose a date](index.html) · [Independent practice](Practice.zip) · [Seven stages](lesson.md) · [Instructor key](answers.md) · [Committee memo](memo.md)

**With the original 1.5-minute tolerance, moving a future shift saves no reservations.** On the roster with 20 ward evenings, all but two dates require a substitute on call. On the roster with 22, every date does. An extra analysis at wider tolerances shows when a move matters and why a training threshold may not hold on later arrivals.

## Compare the same promise

A worker covers either an academic office or a ward desk on three evenings per week over 13 weeks. Hold [the earlier two calendars](../shared_shift/README.md) fixed. Give the worker one paid absence, on each possible date in turn. A missed ward shift removes the late terminal from the model. A missed academic shift removes four hours from the weekly pool. If allowed, move at most one later ward shift to the office. A substitute reserved for that exact date restores the intact assignment. No one performs both jobs.

Keep 64 academic requests on track. Sum the weekly numbers waiting. A request unfinished for two weeks contributes twice. Reject any service or teaching gap, more than two weeks of individual delay, any closing backlog or a total above the selected ceiling. Compare average ward waiting with that same intact roster. Use the 64 training quarters to book reserve dates before looking at the fresh arrivals.

| Roster | Allowed increase in minutes | No changes | Later movement allowed | Dates above target on retest with moves |
|---|---:|---:|---:|---:|
| 20-11 | 1.5 | 37 | 37 | 0 |
| 39-10 | 1.5 | 39 | 39 | 0 |
| 20-11 | 4 | 32 | 32 | 2 |
| 39-10 | 4 | 31 | 22 | 8 |
| 20-11 | 5 | 27 | 27 | 0 |
| 39-10 | 5 | 24 | 15 | 0 |

The middle two counts are the number of dates needing a standby agreement. The last column counts dates whose **mean** increase exceeded the margin in 128 fresh quarters. All rows use a ceiling of 11 request-weeks. The [original protocol](design.md) and [additional limits](extension.md) distinguish the primary case from the exploratory four- and five-minute results. A response tested on two different dates can produce the same weekly pattern. Do not treat dates, calendars or limits as independent observations.

**What changes on date 6?** On roster 39-10, moving date 7 avoids leaving an academic request unfinished. The estimated increase of 3.82 minutes in training rises to 4.20 minutes in the retest, with an approximate paired simulation interval of 3.73 to 4.67. It spans four minutes. Across all eight four-minute mean misses on that roster, no lower interval endpoint exceeds four. Retain uncertainty and the failed point comparisons. Date 25 has 48 quarters above five minutes under the five-minute plan. This exercise cannot determine an acceptable service limit.

## Rebuild

Run `python3 -B -m unittest discover -v` in this directory. A temporary copy of the calculations reproduces all tables and the lesson materials. To regenerate locally run `python3 -B reserve.py`, then `python3 -B quarters.py`, `python3 -B exercise_kit.py` and `python3 -B dashboard.py`. The first script uses the existing [weekly requests](../../researchoffice/RA-03/inputs/quarter.csv), roster and training scores. The [frozen selections](selection.txt) must agree before the second script generates arrivals. It reuses the [original queue engine](../shared_shift/shifts.py) with new indices 320–447. All eight patterns are replayed across 13 weeks per quarter, with 36 new requests per week. No actual visit records, new sources or clinical uses. See [policy boundaries](routes.md).

- [Limits](limits.csv) records two calendars, three rules, four delay ceilings and ten mean limits. Blank rows marked baseline have no valid starting roster. Free and high retainer columns include the worst single call at $0 and $50 per reserved date. The regular cost uses $25.
- [Selections](decisions.csv) records the chosen role string per absence. A dash is a missing shift supplying no hours. For ward lookup only it maps to the pattern with no extra ward hours. A replacement restores the original string. A blank best_without_backup means no office-feasible option. The delay column counts request-weeks.
- [Held-out weekly traces](weeks.csv) contain placement waits summed in minutes, long waits above 60 minutes, counts of service events and occupied terminal minutes. [Date-level outcomes](detail.csv) use paired differences from the intact schedule across the same arrivals. Intervals use 1.96 standard errors across quarters. No adjustment for multiple comparisons. [Summaries](summary.csv) report the first maximum if dates tie.
- [Tests](test_relief.py) check the assignment against a cumulative capacity reconstruction, enumerate every permitted future response and compare all training choices and held-out summaries. Replay checks inspect room reuse and staff minutes. [Browser checks](browser.cjs) require local Chrome and Playwright.

No outside review, staffing entitlement, cost quote, legal terms or operational validation is assumed. Fee thresholds and instantaneous replacements are fictional. A second simultaneous absence or a partially covered shift would require another design.
