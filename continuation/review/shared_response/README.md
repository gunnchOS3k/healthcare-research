# Can the same worker cover both follow-up desks?

[Start with four jobs](practice.md) · [Separate answer key](answers.md) · [Locked design](design.md) · [Sources and assumptions](sources.md)

**HQ-02 and PE-04 · private teaching comparison.** Keep separate coverage in the exercise if both best-case counts must be protected. When one person is shared, even perfect knowledge of future demand cannot achieve them together. The two offices are fictional. No assignment of staff or report handling is proposed.

## Two different comparisons

At a minute-210 opening with immediate confirmation the earlier separate schedules require the same person twice during minutes **215–225 and 230–240**. The first overlap pairs R09 with Q07. The second pairs R10 with Q08. That is 20 minutes of simultaneous demand across the two duties. This calculation uses actual scheduled service, including work that ends late.

| Case | On-time receipts out of two | On-time follow-ups out of ten |
| --- | ---: | ---: |
| Two workers, original queue orders | 2 | 7 |
| Two workers, best orders with advance knowledge | 2 | 9 |
| One worker, both receipts protected, switch costs 0 minutes | 2 | 8 |
| One worker, both protected, switch costs 5 or 10 minutes | 2 | 7 |
| One worker, maximize follow-ups alone | 0 | 9 |

The first row serves late jobs in order. The others bound timely work only and may defer late jobs. The one-worker ceiling of eight therefore cannot establish an improvement over a staffed desk delivering seven. More staff time, qualification, backup, break coverage, safety pathways and the burden on delayed groups remain unpriced and unverified. Do not treat any late job as canceled. There is no evidence on severity or disparities here.

## Check the result by hand

Q04 already needs 20 minutes with only 10 left at release. This caps timely Q jobs at nine. Q07 and Q08 each need 20 minutes inside 200–240. Timely R09 and R10 need another 20 minutes in this interval. Keeping both receipts costs at least one otherwise feasible Q. With a five-minute switch, one Q plus both R jobs would need 45 minutes. See the [worked proof](answers.md) and the [full witness times](results/plans.csv). In the first shared schedule with both receipts, Q04 and Q08 remain for separate service. No earlier response time changes.

A later opening can mask failure. At 230 with no extra confirmation, the original queue order misses both receipts. Giving R10 the first slot can still meet its deadline. At 240 neither can succeed. In **all nine** of the 18 settings where the two independent maxima coexist, zero timely receipts are feasible.

## Reproduce

Run `python3 -B shared.py` then `python3 -B -m unittest discover` here. The first command checks the source digests and recomputes each table in memory. Add `--write` only to regenerate the tables. Standard Python library, integer minutes, deterministic, no fitted distribution or sampling interval. The input timestamp and checksums record the local design before the new calculation. It builds on known earlier results. It is exploratory.

- [Separate jobs](results/separate.csv) contains the binding release and cutoff, duration and earlier start, finish and timely flag. The first two parameters set desk opening and added confirmation minutes. [Conflicts](results/overlap.csv) uses the shared portion of two half-open intervals.
- [Summary](results/summary.csv) adds changeover minutes. Lost Q is the unconstrained Q maximum less the maximum at best R. Joint best indicates simultaneous feasibility only. [Trade-offs](results/counts.csv) show one best Q per feasible R total. Nondominated means no improvement of either count without a loss in the other. Setup and finish describe one witness, not the cheapest schedule.
- The tests independently place the jobs backwards in time for all 18 conditions, enumerate smaller examples, compare both earlier clocks and check every stored witness against its deadlines. Technical reconstruction does not establish human understanding or real capacity.

**Board challenge.** Does a smaller loss with later opening support cutting coverage? First check the absolute number of protected receipts. Then ask for role permissions, measured change times, arrival logs and the disposition of every delayed duty. Keep escalation independent. Neither a logged receipt nor an additional response proves a problem was resolved.
