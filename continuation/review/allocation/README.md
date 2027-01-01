# Executive allocation and strategy · Projects 49–51

Private exploratory exercises, 1 January 2027. The three cases reuse distinct fictional [planning pilots](../../planning/README.md). No common populations, combined budgets, empirical claims or authorization to act. Start with [independent practice](learn.md), then the [key](answers.md). The [frozen design](design.md) specifies all comparisons. A [later boundary calculation](boundary.md) is labeled separately.

## 49 · HF-05 · A longer accounting window changes the promise

[Scheduling memo](schedule.md) · [Visit frontier](results/frontier.svg) · [305 breakpoints](results/frontier.csv) · [192 choices](results/HF-05.csv)

For $1,400 weekly, three teaching hours each week, a two-slot floor and no staff loss, replacing the weekly floor with a block requirement raises bookable visits from 16 to 17 and spending from $2,200 to $2,300. Two district-weeks then have no service. Of 96 matched cases, both rules fail in 38. The block rule alone fits in two. It adds slots in 25 of 56 cases feasible under both rules, with unchanged totals in 31.

The first five columns select weekly budget, weekly protected hours, common floor, hours lost in week two and accounting window. Each district must receive twice the floor over a fortnight under the longer rule. Visits and spending span both weeks. Short weeks counts district-week pairs below the weekly target. Worst gap is the largest such shortfall. Loss uses the zero-floor case under matching resource limits. Blank outcome fields with feasibility zero indicate no admissible schedule. Missing frontier curves indicate infeasibility at every cap.

## 50 · HS-01 · The timing of an equal loss changes opening dates

[Strategy and triggers](strategy.md) · [54 schedules](results/HS-01.csv) · [378 ledger rows](results/ledger.csv)

Under Buffer, base 60 and dip 40, the same five-year receipts of 220 place the training room in year five, four or three for early, level and late losses. Early and late losses leave 75 and 59 at year five. All 54 schedules retain at least 20 across two additional years without receipts. The lowest year-seven balance is 25. An exploratory extension asks how many full years of zero receipts after year five could be covered. At fixed commitments the first breach in these two Buffer examples occurs in year ten and year nine respectively. These are exposure calculations without forecasts.

The first four columns select base, dip, timing and reserve rule. Amounts are thousands of illustrative dollars. A phase year of zero means unfunded. Ledger gate zero means no decision in that year. Restart gap is extra cash required at that decision. Bridge gap measures the two-year stress reserve deficiency under any rule. Full years, first breach and breach close belong to the exploratory extension only.

## 51 · HS-04 · Repeated service hours can provide backup

[Proposed outcome agreement](agreement.md) · [Partner map](results/partner_map.svg) · [42 area-time cells](results/slot_map.csv) · [96 choices](results/HS-04.csv) · [168 stress records](results/states.csv)

Bridge adds the most listed hours in priority zones at either cutoff. Before 20, the $510 Bridge and East pair and $750 three-partner offer both list six priority hours. After any one cancellation their worst totals are three and four, respectively. Only the latter preserves at least one hour in each zone. Under the joint provider loss and shared closure even all three fail that guarantee. No delivered hours are observed.

The first four columns select exclusive end hour, budget, allowed disruptions and minimum new hours in every priority zone under every allowed state. Guaranteed priority is the lowest simultaneous total. Minimum Hill and Park outcomes may come from different states. Blank cost per guaranteed hour indicates zero guaranteed hours or infeasibility. A feasible offer called None represents the empty set. Candidate states are independent of the budget. Check listed and adverse delivery against the same baseline.

## Checks and next evidence

The [control replay](results/controls.csv) matches all 734 rows across eight earlier files. [Ten checks](test_allocation.py) cover independent minimum-cost enumeration, cash reconstruction from phase dates, a separate binary calendar, state-specific disruption totals, local links, vector graphics and byte regeneration. [Recorded run](checks.txt). From this directory, Python 3.9 or newer with the standard library is sufficient. The optional rebuild requires an unused destination.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c boundary.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py --output replay
```

A03 needs defensible service and teaching requirements, staff availability, costs and independent validation. G11 still needs separate emissions, waste and delay measures. A07 requires reviewed comparable cases, human scoring and authorization before any learner study. The strategy exercise measures no educational effect. G09 requires validated calendars, eligibility, linked geographic reach, transport, household overlap and partner reliability. All priorities, agreements and approval pathways remain hypothetical. No manuscript or submission has been changed.
