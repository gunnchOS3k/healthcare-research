# 106–108 · What happens when a planned option disappears?

[Practice archive](Practice.zip) · [Seven stages per project](learn.md) · [Separate key](answers.md) · [Exploratory plan](design.md)

Three separate AI-assisted exercises with fictional quantities, networks and calendars from the [supplies](../../supplies/README.md) and [facility](../../facility/README.md) pilots. The scenarios have no empirical weights. Keep these outputs private. No actual procurement, building access determination or maintenance recommendation.

## SC-05 · Keeping a lighter order within budget

[24 decisions](results/SC-05.csv) · [144 substitution bills](results/substitutions.csv)

With a $1,500 ceiling, ordinary light limits and $35 additional charge per emergency standard lot, requiring the whole order to fit even after one item's lighter option disappears costs **3,740 extra grams under normal supply**. It avoids four underfunded cases. The all-standard order needs $1,287 and 27,400 g.

| Rule | Light lots A to E | Ordinary dollars | Ordinary grams | Highest required dollars | Highest required grams | Largest gap |
|---|---|---:|---:|---:|---:|---:|
| Normal | 4, 5, 1, 4, 2 | 1,489 | 17,570 | 1,639 | 21,310 | $139 |
| Protected | 3, 2, 1, 3, 1 | 1,419 | 21,310 | 1,491 | 23,470 | $0 |

Select cap, half-limit flag, per-lot premium and rule. The normal rule minimizes ordinary grams. Protected minimizes the largest required grams among fully funded plans. Feasible counts refer to the rule's constraint. A breach denotes an unfunded replacement bill. Exposed lots count the largest number needing replacement in any breached state. Different losses can produce the maximum dollars and maximum grams. The result assumes ample standard supply and full cancellation credit. Broader G11 work needs comparable life-cycle boundaries, transport data and a common service unit.

## FS-01 · Closing a link for work

[12 schedules](results/FS-01.csv) · [96 workdays](results/workdays.csv) · [576 weighted journeys by stream](results/journeys.csv) · [Routing diagram](results/routing.svg)

In North with 375 journeys, closing D–H for work takes 26,600 daily metres before any surprise. Closing B–F takes 29,700 m and retains paths under **every single additional corridor interruption**. With D–H closed, four of eight states disconnect journeys, up to 185. The extra C–D interruption below disconnects 115.

![North layout showing available and unavailable routes under two maintenance closures](results/routing.svg)

Select layout, A–F trip multiplier and planned closure. Each plan includes one ordinary workday and seven additional corridor losses. The network distance is withheld as −1 if any demand is disconnected. The same rule applies to worst daily metres over the eight states. Stair exclusion is a modeling convention. Weighted lengths omit mobility needs, route suitability and queues.

## FS-05 · Service windows and inspection frequency

[60 cost comparisons](results/FS-05.csv) · [Year-one maintenance calendar](results/calendar.csv) · [12,000 annual outcomes](results/years.csv)

Compare a fixed eight-week interval at slope 2 and $75 per lost hour over 200 matched years. Carrying blocked inspections into the next open week saves **21.22 lost hours and $2,493.50 in annual mean cost** against skipping. At these parameters the lowest observed mean is at four weeks under skip and eight under defer.

| Calendar | Visits | Planned hours | Mean repair hours | Mean bills | Mean all-in cost |
|---|---:|---:|---:|---:|---:|
| Clear | 7 | 14 | 30.730 | $2,584 | $5,938.750 |
| Skip | 4 | 8 | 59.665 | $3,584 | $8,658.875 |
| Defer | 7 | 14 | 32.445 | $2,682 | $6,165.375 |

Select interval, slope, hourly price and calendar. The calendar covers the first draw for every policy. Recovered visits are added on previously unscheduled weeks. Merged dues add no appointment. The paired dollar change and approximate simulation bounds are versus the **same interval with clear timing**. The earlier pilot instead used four weeks. The preferred flag selects the lowest mean within each slope, price and calendar. No operating standard follows from fictional age effects, absence dates or costs. G02 would need measured route, timing, crew and equipment interactions and a shared service workflow.

## Verification and restart

Run here with standard Python 3.9+ in the private continuation tree.

```
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py fresh-output
```

Use a fresh directory name for each export. The checks compare [5,156 preserved rows](results/controls.csv) before the extensions, recalculate the decisions by direct billing, a distance matrix and a separate pending-visit model, and rebuild every output and the practice archive in a temporary folder. [Check log](checks.txt) · [Frozen source hashes](inputs.sha256) · [Output hashes](proof.sha256). The practice archive contains only four original input tables and reconstruction instructions. Human reconstruction, domain review and validation remain open.
