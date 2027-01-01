# SC-01 • What does a stock reserve cost the other desk?

**Private G01 teaching exercise.** Try [two days by hand](START.md) before consulting the [instructor key](key.md). [Inputs and design](design.md) · [policy and literature checks](sources.md) · [policy holds](routes.md) · [follow-up](close_design.md).

With a four-unit reserve, 849 of 1,024 simulated seasons reached the overall 98% target. Serving morning requests first also achieved 849. The counts at each desk moved in opposite directions. A manager needs both numbers before changing a service promise.

| Allocation rule | AM misses | PM misses | Seasons meeting AM target | Seasons meeting PM target | Seasons meeting overall target |
|---|---:|---:|---:|---:|---:|
| Morning first | 6,851 | 5,068 | 901 | 626 | 849 |
| Keep 4 | 9,616 | 2,359 | 835 | 873 | 849 |
| Keep 8 | 12,596 | 682 | 760 | 986 | 836 |
| Allow waiting to close and serve PM first | 10,708 | 1,211 | 805 | 940 | 849 |

Each row has 943,368 morning and 285,665 afternoon requests summed over the same seasons. The morning and afternoon target columns count seasons separately. They need not refer to the same seasons. [All totals](totals.csv) · [paired calculations](contrasts.csv) · [matched seasons](primary.csv).

## Where the 56 units went

Each season inherits the [original purchase rule](../order_service/README.md) for a generic item, 40-unit split lots, a 90-unit trigger, a $12,000 ceiling and independent short or long supply times. Stock and requests are synthetic. The study replays the same orders even if a different service rule would have changed the trigger. Spending summed over the 1,024 seasons is $12,024,600 under every allocation rule in this comparison.

Keeping four saved 2,709 afternoon requests and lost 2,765 additional morning requests. The remaining 56 units were still on hand at the end. The mean increase in missed requests was 0.055 per season, approximate paired Monte Carlo interval 0.041 to 0.069. The change in closing-stock charges was 5,740 cents across all seasons. Ignoring costs and delay, four beats zero on weighted misses only when an afternoon miss has more than 2,765/2,709 times the weight of a morning miss. This comparison cannot set a service priority.

The afternoon share changes the result. With one eighth of daily demand rounded down, keeping four added 388–1,192 total misses across each set of 1,024 seasons, depending on the historical supply and policy configuration. With three eighths, afternoon demand is always at least four. The reserve then leaves no stock idle if anyone was refused that day, and aggregate losses match the morning-first rule in all nine configurations.

## Can waiting help?

The original [flexible deadline](timing.md) protects the maximum possible afternoon amount. A [second comparison](release.csv) instead keeps four in all alternatives. Returning leftovers only on day 60 recovered 20 requests from 634 held pending, with no additional afternoon misses. Allowing return every day kept 2,792 requests waiting, of which 104 succeeded. It removed all 56 additional aggregate misses but increased afternoon misses by 21 versus carrying four. Season 22 in [the trace](release_seasons.csv) shows why.

Preserve the current exercise rule when deadlines are fixed and all misses have equal weight. If deferral is allowed, report late failures as well as total fulfillment. These choices do not estimate real preferences, reliability or actual purchasing performance. The extension uses the same synthetic paths. It supplies no new independent sample.

## Reproduction notes

Run `python3 -B -m unittest discover -v` here. The nine tests include all 9,216 prior season records, one-unit-at-a-time checks, separate same-day logic, a corrupted source value and exact output regeneration. Run `python3 -B desks.py` and `python3 -B release.py` to compare stored tables. In a fresh copy without output CSVs run `python3 -B desks.py --write` first and then `python3 -B release.py`. The original procurement simulation is not imported. Five distinct seed positions per season recreate demand, both supply delays, copying and persistence. The score streams repeat across policy comparisons. The denominator for a paired interval is 1,024 seasons. Columns ending in lo and hi give the paired mean plus or minus 1.96 times its estimated standard error, without simultaneous coverage. The initial stock is 100. An unmet request is lost once. The floor called close follows the flexible rule, while the numerical floors expire morning demand immediately. Holding is in cents and procurement in dollars.
