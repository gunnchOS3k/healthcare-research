# Facility route and service planning · 27 December 2026

Independent fictional settings. Freeze before computing. No measured routes, accessibility determination, equipment safety basis or actual maintenance recommendation. The two models cannot validate a hospital. Keep alternative and infeasible scenarios. No tuning.

## FS-01

Trace six one-way demand streams on each of two eight-node undirected fictional floor networks. Always exclude stair edges. Compare all routes available, bridge closed and bridge plus east connector closed. Stress reception-to-lab trips by doubling them. Find shortest remaining accessible routes with alphabetic node sequence tie breaking. If any route cannot be served, withhold the aggregate distance using −1, give the disconnected trip count and avoid ranking that plan. For feasible networks report trips times distance, average and longest route. The inputs represent recurring workdays, not unique visitors.

## FS-05

Analyze a single nonclinical support cart over 52 weeks across 200 generated calendars. Inspect at opening of week one and every 1, 2, 4, 8 or 13 weeks thereafter. Each inspection takes two unavailable hours and $150. Inspection restores the modeled age to zero. Remaining failure probability is (1 + 2a) percent or (1 + 5a) percent for a whole weeks since inspection. A uniform draw from 1–100 at or below that percent triggers one repair for $400 plus 4–12 outage hours. The repair fixes that interruption only. It does not reset inspection age. Planned and unplanned hours do not overlap. Price all downtime at $0 or $75 per hour in addition to service bills. Compare total dollars, direct expense and hours separately.

A run is one fictional year. Use independent calendar seeds across runs and identical weekly draws within each paired comparison. Report incremental annual cost against four-week inspection and paired approximate simulation bounds at mean ±1.96 times sample SD divided by sqrt(200). Fixed sample size gives a standard error of about $35 if paired SD is $500. Keep all trials, no population inference. Compare mean costs within matched assumptions, shorter interval on ties. No actual recommended frequency can be inferred.
