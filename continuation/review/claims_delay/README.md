# G04 / VC-01 · What do payment totals leave unknown?

**Even exact payment counts, dollars by lag and all four quarter closes leave room for opposite cash outcomes.** The same $30,000 opening balance, $10,131.20 annual margin and $40,131.20 final cash support two schedules with minimum monthly closes of **−$9,164.40** and **+$4,710.60**. One has no collections in month 5. The other receives $14,414.40 just then.

Private exploratory work, 1 January 2027 UTC. [Decision memo](memo.md) · [Independent practice kit](practice.zip) · [Seven stages](learn.md) · [Worked key](answers.md) · [Publisher checks and evidence limits](evidence.md)

## Which information matters?

The [existing workbook](../payment_workbook/README.md) gives every ordinary receipt the same lag. The [earlier timing study](../payment_timing/README.md) changes the day of collection within a fixed month. Here the question runs in reverse. Which month-end histories can have exactly the same reported delay totals? No forecast distribution is assumed. All 12 fixed service amounts, service costs, terms and opening cash are known. The report hides which service month got which lag. The original one-, zero- and three-month lags apply separately to the twelve payments. A single positive $3,000 settlement clears in month 16 for all histories. [Frozen design](design.md)

A **mixed group** contains at least one schedule with a negative monthly close and at least one whose monthly closes all reach zero or more. Each new disclosure adds to the previous one. The denominator in the third column counts groups. Each schedule counts once in the fourth column in each row's partition.

| Known to the reviewer | Distinct reports | Mixed reports | Schedules in mixed reports | Largest spread in minimum cash |
|---|---:|---:|---:|---:|
| Counts by lag | 91 | 53 | 498,179 | $30,318.80 |
| Add dollars by lag | 75,528 | 30,024 | 278,794 | $27,614.40 |
| Add month 12 cash | 155,754 | 38,455 | 175,141 | $27,585.60 |
| Add months 3, 6 and 9 cash | 413,343 | 10,005 | 23,268 | $13,875.00 |

All four rows partition the same 531,441 histories. More detail can split one mixed group into several smaller mixed groups. It cannot make a previously resolved schedule ambiguous. Reporting counts and dollars fixes both the unweighted and dollar-weighted average lag. The counterexample survives knowing those two averages. The endpoint spreads are attainable, with no claim that intermediate dollar values occur. [All partitions summarized](results/summary.csv) · [Bounds for all 91 count vectors under each rule](results/bounds.csv) · [Paired ledgers](results/paths.csv)

## Fewest additional monthly closes

With exact reports and no restriction on payment order, the opposing pairs still consistent with the quarterly report differ on just three possible sets of extra dates. These sets are {2, 5}, {2, 11} and {5, 11}. That statement concerns **which dates differ between paths**, not which dates have deficits. Even month 2, which cannot have a deficit here, can resolve hidden timing. Any two of months 2, 5 and 11 suffice. Every one-date choice leaves some opposing pair indistinguishable. This result concerns a fixed list chosen before seeing the report. It determines only whether the minimum is negative. A direct report of the minimum would answer the question by construction.

[Difference witnesses](results/differences.csv) · [All 256 subsets under each rule](results/subsets.csv) · [Shortest sufficient lists](results/minimum.csv)

## What breaks the result?

These [additional diagnostics](stress_design.md) were specified **after** the first enumeration. [Separate calculation](stress.csv)

| Payment order | Possible lags | Resolution of published amounts and quarter closes | Mixed quarter reports | Smallest number of extra exact closes |
|---|---|---|---:|---:|
| Unrestricted | 0, 1, 3 | Cents | 10,005 | 2 |
| Unrestricted | 0, 1, 3 | Nearest $100 | 12,752 | 3 |
| Unrestricted | 0, 1, 3 | Nearest $1,000 | 19,708 | 5 |
| Service order, ties allowed | 0, 1, 3 | Cents | 0 | 0 |
| Service order, ties allowed | 0, 1, 2, 3 | Cents | 5,582 | 2 |

Under ordered payments with no two-month option, a three-month lag can only be followed by another three-month lag. The last block of threes is fixed by its count. Exactly 8,191 schedules meet that restriction. Within this case the count alone settles the sign, with deficits at three or more such delays. Adding the two-month option permits an ordered sequence to step back from three to two. Among 797,161 ordered schedules the conclusion changes. The dates 4 and 5 together are then the smallest sufficient list. These are model sensitivities. No real payment priority, reporting practice or reserve requirement is inferred.

## Audit and replay

The [first implementation](solve.py) adds receipts on their collection dates. The [second](stress.py) subtracts unpaid ordinary amounts from cumulative earnings after costs. For a service-month close, unpaid earnings can only be drawn from the current and previous two service periods. With fixed counts so far and the last two lags retained, a new lag determines that closing balance. For each state, carry forward the smallest and largest prior minimum, taking the lesser of each and today's close. This is exact because taking the lesser is monotone, and future options depend only on the retained state. The independent recurrence matches all 182 profile bounds and counts. Positive runoff cannot lower the minimum after month 12.

The [nine tests](verification.txt) also check the fixed visit comparison, all three original homogeneous lags, the saved workbook and the earlier timing study. To match the common settlement date, remove any earlier original settlement from cash until month 16. The unadjusted historical files remain intact. The tests independently filter the worked report, check a second counterexample with lag two and reproduce every table and the learner kit byte for byte.

Use Python 3.10 or newer with the standard library from this directory. The workbook is read as a local ZIP for its saved control values. No network or spreadsheet software is needed. The last three commands take fresh output paths.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c primary.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B solve.py repeat
python3 -B stress.py stress-repeat.csv
python3 -B kit.py repeat.zip
```

The primary freeze covers the initial design and previously saved inputs. The second covers the additional test plan, original enumeration code and its tables. A changed workbook export can differ in bytes even if numbers match. Preserve the original and investigate differences before reusing results. These local checks do not document independent human replication, external calibration or approval.
