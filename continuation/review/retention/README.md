# Visibility, data retention and dated evidence

Private administrative simulations • 1 January 2027 UTC • HG-01, HG-02 and HG-04. Each study has its own inputs and clock. No operational controls were inspected or changed. The issue log models documentation alone.

[Independent kit](Practice.zip) · [Walkthrough](learn.md) · [Key](answers.md) · [Design](design.md) · [Comparison chart](contrast.svg) · [Earlier exercises](../../permissions/README.md)

## 85 · Prefer a fresh task display when extra visibility is unacceptable

[Role and task matrix](results/matrix.csv) · [Role totals](results/roles.csv) · [96 settings](results/HG-01.csv)

All eight tasks succeed using their own fields. In the two-minute gap example, keeping fields for five minutes saves seven openings and introduces 74 excess field-minutes. Three occur during active work. Reversing order raises active excess to twelve, with the same overall total. A smaller fixed display fails five tasks. Check duties, exceptions, opening times and actual close behavior independently. An opening has no observed monetary value here. The number of fields ignores differences in sensitivity.

## 86 · Retain tick detail locally if the task only requires count and mean

[99 budgets and orders](results/HG-02.csv) · [396 packet decisions](results/transfers.csv)

```text
Fictional logger L1                 One-minute array               Local test recipient
16 expected tick rows  ──raw──────► identifier, tick, time, value ──► derive summaries
                       └─group────► minute, count, mean          ──► pool by count
                            └─────► add peak if required         ──► check peak coverage
```

| Privacy or interpretation risk | Exposure in this exercise | Conditional control to verify |
|---|---|---|
| Raw identifier and time series retained outside the logger | Every transferred raw minute | Specify why tick-level data are necessary, where stored and when removed |
| Timing detail survives aggregation | Minute remains in each format | Assess minimum necessary resolution separately with each approved purpose |
| Detailed peaks exceed the summary objective | A peak field still describes the most extreme retained reading | Omit when unnecessary and re-evaluate usefulness with authorized reviewers |
| Silence treated as zero | A budget may omit the empty minute or an occupied one | Expose separate unknown and explicit-empty counts and hold completeness claims |

At 120 bytes, the order alone changes the available mean from 6.6 to about 5.17 degrees per second. Each order sends 107 bytes. Neither supports a complete four-minute report. At 143 summary bytes all four are available. The earlier single-array cost differs because this design pays separate brackets per minute. No claim of anonymization, validated device performance or real wire efficiency.

## 87 · Require a calendar with the decision-day checklist

[75 decision checks](results/HG-04.csv) · [Daily contract review log](results/log.csv) · [Earlier issue checklist](../../permissions/results/HG-04-trace.csv)

Require a commitment, the specified item type, signoff, a valid issue date and actual availability on each required day. V1 passes day 30 under prompt and seven-day posting with a 60-day limit. The latter leaves six earlier days without support. The other three vendors retain unresolved deficiencies. Require accountable reviewers to verify the originals, missing files, exceptions and approvals. No vendor passed a real evaluation. The fixed one-replacement assumption limits longer-term interpretation.

## Reproduce from this directory

Use a new path each time. Python 3 and its standard library suffice. The [control file](results/controls.csv) reconciles 75 earlier settings with both saved views. [Tests](checks.txt) separately check minute intervals, document dates, transfer selection, edge conditions, complete output regeneration and the input-only archive.

```sh
shasum -a 256 -c frozen.sha256
python3 -B measure.py fresh
diff -r results fresh
python3 -B pack.py starter.zip
cmp starter.zip Practice.zip
python3 -B chart.py new.svg
cmp contrast.svg new.svg
python3 -B -m unittest -v
```
