# Five extension studies • private evidence record

From this directory use `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v` with Python 3.9+ standard library. See [protocol](protocol.md), [pre-run design and input hashes](freeze.txt), [checks](tests.log) and [outputs](results/). All original studies remain separate. These are AI-assisted arithmetic and sensitivity checks, with no human adjudication, publisher clearance, causal interpretation or institutional approval. Revisit the exact drafts and their prior public visibility before further use.

## PH-01 / D02 • One timetable screen

[Original ACS inputs](../../../projects/PH-01/households.csv) yield no-vehicle rates of 26.59% for Chicago and 7.19%, 3.38% and 4.76% for Lake, Porter and LaPorte respectively. In areas.csv margins are published 90% margins on household counts. Geographic scope differs. No Chicago route is modeled.

On 27 December 2026 we inspected the [city route page](https://michigancityin.gov/city-departments/transit/transit-triangle/), its [posted timetable](https://michigancityin.gov/wp-content/uploads/2025/07/Transit-Triangle-Commuter-Sheet.png) and [provider hours](https://www.swansoncenter.org/access-center/). Source timetable digest b2278b0763efaa4cc9e00ed67b9ca3f8d775ab89fb88ed6766fa4df67f00c89f. itinerary.csv uses local minutes after midnight for four listed Marquette Mall departures with outbound and return-direction Swanson stop times. Provider intake hours begin at 09:00 on both study days and end at 14:00 Tuesday and 17:00 Wednesday. Two hours is the provider's planning duration. Three hours stresses queue delay.

**Address discrepancy.** The timetable stop is at 7002 W 400 N while the Michigan City access page lists 7224 W 400 N. The city overview's geographic grouping also warrants verification. No physical route, safe transfer, current service date or return to the original departure stop is established. The timetable screen finds two compatible departures Tuesday and two or three Wednesday. For trip 3, 13:42 plus a 30-minute delay, 30-minute transfer and two-hour visit ends 16:42, with another half hour needed before boarding. That misses the last return-direction stop at 16:42. This timing sensitivity cannot guide a real trip. D02 still needs route geometry, actual destinations, access from origins and observed travel, distinct from D01's digital gaps.

## CP-02 / G09 • One site unavailable

Using [original hypothetical partners](../../../projects/CP-02/partners.csv) and [206 public origins](../../../projects/CP-02/tracts.csv), each trip takes ten minutes plus 3.125 minutes per straight-line kilometer, approximating degrees by 83 km longitude and 111 km latitude. Empty origins drop out. The full tract extract matched independently retrieved ACS data in [community](../../community/rebuild.log). These sites, costs and opening windows are invented. None corresponds to PH-01's timetable.

Across all six scenarios A+C wins nominal and outage criteria with the tie rule. In daylight at 30 minutes it adds 5,608 modeled no-vehicle households and retains at least 1,707 if one option closes. B+C has the same floor at 75,000 dollars versus 90,000. It adds 4,664 after removing 98 duplicated counts. A lower-cost-first tie rule could reverse the choice. Do not infer use or recommend funding without validated hours, local priorities and uncertainty in household weights. G09 focuses on portfolio failure, distinct from D02 timing and CP-01 indicator choice.

## HW-01 / A04 • Missing responses

The [fictional cohorts](../../../projects/HW-01/cohorts.csv) supply voluntary exits and survey responses separately. Within unit and band let p be shifted respondent prevalence. For missing responses use k × p / (1 − p + k × p). Combine by response fraction and give units equal weight. Halving and doubling missing odds tests opposite selection directions. Five points represents one classification change per twenty responses as a stress scale, without instrument calibration.

The higher-minus-lower exhaustion gap spans −0.037 to 24.741 points. At equal odds and no shift it is 12.298 points. A tiny reversal in one corner does not establish a protective effect. The separate voluntary exit contrast stays at −1 point. Obtain validated measures, response patterns and prospective follow-up before studying mechanisms. G14 costs would require vacancy and replacement evidence beyond these counts.

## HQ-05 / QI01 • Third change

The [original audit](../../../projects/HQ-05/audit.csv) found 113 verified forms of 120. The [historical baseline](../../../projects/HQ-05/weeks.csv) sets a 14-minute ceiling. In truth.csv synthetic IDs are common across alternatives. The targeted review checks up to nine planted errors plus eight false alerts. At six minutes per alert, catching all errors gives 116 verified forms at 13.85 minutes each. Missing every second error leaves 112 verified. A 12-minute review fails the time gate even with perfect correction. Four of nine grid cells pass, with no probabilistic meaning. Delays are staff process minutes, excluding queueing. QI01 remains only a component of G20. Human reconstruction of separate studies remains open.

## VC-01 / G04 • Liquidity and signed risk

The [monthly inputs](../../../projects/VC-01/months.csv) retain fictional costs of 6,000 dollars plus 75 per visit, fee of 140 per visit and 14 per member adjusted by ±4% around a 90% process threshold. Compare a benchmark of 10 per member-month with scaled external dollars. The [historical CMS explanation](https://www.cms.gov/newsroom/fact-sheets/methodology-determining-shared-savings-and-losses-under-medicare-shared-savings-program) supports the general idea of benchmark comparison and losses only. No current program term, settlement delay or pricing calibration is inferred.

Net is cumulative receipts less expense over 24 months after collection losses. Cash opens at 30,000 dollars. At baseline volume and full collections, 50% downside and unscaled outside spending, linked net of 10,131.20 coexists with a cash trough of −9,703.80. Delaying settlement from month 16 to 24 lowers month 16 cash by 3,000 without changing eventual net. In the extreme of 20 extra monthly visits, zero ordinary collections, double outside spending and full downside, linked loss reaches 288,000. Validate utilization, contractual limits, collections and payment dates before relying on any liquidity estimate. Distinguish contract timing from G14 staffing costs.
