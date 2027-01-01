# Which office gets the evening shift?

[Change the roster](index.html) · [Blank practice kit](Practice.zip) · [Seven learning stages](learn.md) · [Instructor key](answers.md) · [Board memo](memo.md)

A single worker can cover the ward desk or protect academic time. With a **20-shift ward ceiling**, the first training plan to reach half of the reference gain deferred three specific research requests by a week each. In 128 new synthetic quarters that choice shortened average placement wait by **23.52 minutes**. It still took longer in four quarters. Verify real deadlines before treating any delay as affordable.

## Where the trade-off comes from

The new [shared calendar](design.md) starts from an existing congested ward and the separate [RA-03 requests](../../researchoffice/RA-03/inputs/quarter.csv). The only bridge is one fictional relief worker. Eight rooms require a clean and a post before reuse. All staffed days cost the same for each valid single-worker policy. There are 39 four-hour shifts, each costing $192. The 91-day ward pays for ordinary coverage whether used or idle. The base academic team's wages remain unknown. All policies protect eight teaching hours weekly.

The [first test](evaluation/pairs.csv) follows 64 training quarters with 128 separate quarters. Each has 468 new arrivals. Wait is measured from arrival to placement. Research delay counts one week per four-hour request open at weekly close. Extra timing and maximum-ward cases expose the distinction between a moved shift and a moved obligation.

| Assignment | Ward evenings | Accumulated weeks | Unfinished requests | Mean wait in minutes | Over an hour |
|---|---:|---:|---:|---:|---:|
| All academic | 0 | 8 | 0 | 264.35 | 33.93% |
| Research first | 20 | 8 | 0 | 124.27 | 19.44% |
| Same research completion weeks, retimed | 20 | 8 | 0 | 121.97 | 18.04% |
| Lowest training wait with two-week individual limit | 22 | 27 | 0 | 75.34 | 13.46% |
| Ward whenever coverage allows | 38 | 117 | 16 | 15.98 | 7.10% |
| Both offices every evening, **two workers** | 39 | 8 | 0 | 11.85 | 6.49% |

The primary difference for the 22-shift plan versus research first is −48.93 minutes [−52.17, −45.69]. Both halves give similar estimates, −48.72 and −49.13. The share over an hour falls by 5.98 percentage points [5.60, 6.36]. The 30-minute paid handover reduces the estimated saving to 48.39 minutes. With 14 arrivals daily it reaches 100.65. Timing alone saves 2.30 [1.29, 3.30] under regular demand, inside the five-minute teaching screen. Under heavier intake timing alone saves 15.60 [13.99, 17.22]. The [extra timing comparison](timing.md) followed inspection of training. Limits of one, two and twelve weeks chose the same plan. No weekly plan meets a zero-week limit.

Giving one worker to both offices would understate paired bookings by 156 hours and $7,488. The two-worker row explicitly pays $94,060 instead of $86,572. The 16 unfinished requests in the maximum-ward row are still accumulating delay. Neither row is an eligible single-worker choice with all files closed.

## Can a smaller concession help?

An [additional comparison](frontier.md) fixed [42 budget decisions](budgets.csv) before scoring on **different** quarters 192–319. Two were impossible. Intervals below reflect simulation noise for paired quarters. Each chosen calendar finishes all 64 requests. The references are rescored on these same days.

| Choice | Delay budget | Actual ward shifts | Mean minutes | Minutes saved versus research first | Share over an hour |
|---|---:|---:|---:|---:|---:|
| Research first | 8 | 20 | 120.44 | — | 19.05% |
| Hold the 20-shift ceiling | 11 | 20 | 96.91 | 23.52 [21.40, 25.64] | 15.52% |
| Allow reassignment | 10 | 22 | 96.90 | 23.53 [21.87, 25.20] | 15.39% |
| Earlier optimized plan | 27 | 22 | 75.59 | 44.84 [41.93, 47.76] | 13.33% |

The middle two choices are the first training budgets to achieve half of the gain for their respective ceilings. The paired differences from the midpoint of the two reference waits are −1.10 [−2.53, +0.33] and −1.11 [−2.67, +0.45]. **Both include zero.** The point estimates cannot guarantee half the improvement. Repeated plans across budgets reuse the same data. Real skill, assignment and within-week constraints, staffing costs, clinical safeguards, overtime, demand and equity have no external validation.

## Who waits longer?

A [later review by week](weeks_review.csv) found that a favorable average hides large weekly losses. Compared with research first, 20-11 adds 45.08, 45.90 and 42.74 minutes per new arrival in weeks 1, 6 and 9. Increases occur in 118, 111 and 113 of the corresponding 128 quarters. Gains in weeks 5, 8 and 12 exceed 140 minutes each. These are descriptive checks prompted by the results, using the same test quarters.

The two half-gain candidates differ by 0.012 minutes overall for 20-11 minus 39-10, with a paired interval [−1.224, +1.247]. The 39-10 calendar uses 22 W evenings and postpones only R08.4 and R12.4 relative to research first. It has no week with a higher mean than research first. Individual quarters or arrivals can still fare worse. If no 20-shift ceiling applies, take 39-10 to calendar review first. Confirm whether the weekly pattern, reassignment and those two requests can actually move. The [independent checker](independent.py) now also rejects a duplicated work assignment or a changed arrival even when the remaining event sequence looks possible.

## Verify and trace

Use a standard Python 3 installation from this folder with assertions enabled. Run `python3 -B -m unittest discover -v` for a temporary rebuild and byte comparison. [Local design](inputs.sha256), [training selection](selected.sha256) and [budget lock](frontier.sha256) record the chronology. No independent registration. [Code for calendar and ward](shifts.py) · [Independent overlap audit](independent.py) · [Different optimizer using completed counts](budget.py) · [Tests](test_shifts.py) · [Publisher checks and human tasks](routes.md)

- [Training outcomes](training/weeks.csv), [fixed calendars](training/calendars.csv), [weekly decisions](training/decisions.csv), [timing changes](training/retime.csv) and [request ledger](training/requests.csv). A denotes academic support and W denotes ward duty. Plan letters correspond to Monday, Tuesday and Wednesday.
- [First test inputs](evaluation/arrivals.csv) cover all 14 rows per intake day before filtering. [Weekly outcomes](evaluation/weeks.csv) use q, week, setting and pattern. Wait totals and maxima are minutes. Long is a count. Last is the final audit minute relative to week opening. Mon, Tue and Wed record productive W minutes. [Quarter ledgers](evaluation/quarters.csv) report last as the largest within-week finish. [Summaries](evaluation/summaries.csv) give per-arrival means or percentages. Below, tie and above count signs relative to zero.
- [Complete visits](evaluation/visits.csv) and [worker bookings](evaluation/shifts.csv) for four plans at q=64 are in absolute minutes. Start and clean bound each cleaning. Post and audit are completion times. Each booking lasts 240 minutes. The double case pays F2 for the ward. All other bookings use F.
- [Second test](frontier/scores.csv), [quarter totals](frontier/quarters.csv), [weekly outcomes](frontier/weeks.csv), [calendars](frontier/calendars.csv), [request-level changes](frontier/requests.csv). Names pair a ward ceiling with a delay budget. Negative delta means less wait than research first. Tail changes are percentage points. Half measures distance from the midpoint. The blank kit supplies raw arrivals for all three samples.

Technical exercise only. No evidence of human mastery, institutional permission, publication clearance or a validated staffing recommendation.
