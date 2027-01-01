# Academic center · two days of competing commitments

**Decision for the administrative director.** With 30-day payment terms, the teaching and research option needs interim funding even before extending hours. Keep routine coverage as the funded scenario. Test whether a smaller audit target, new coverage or faster settlement could meet academic obligations before making commitments. These figures describe a fictional ward and office. No prior approval or actual grant activity is implied.

## Inspect one decision

The pooled ward with nine early and four late requests, two standard cleaning shifts and a 300 m route has 21 episodes including eight already present. On the two days, cleaning payroll is $960, dedicated carts $80 and 21 turnover kits $105. Total turnover cost is $1,145 in each comparison. None of the alternatives changes that ward ledger.

| Office arrangement, no outage | Posted | Teaching sessions | Audit files | Office costs | Advance for 30-day lag | Settled cash |
|---|---:|---:|---:|---:|---:|---:|
| Regular, posting only | 21 | 0 | 0 | $562 | $0 | $2,193 |
| Regular, academic | 21 | 2 | 12 | $828 | $173 | $1,927 |
| Extended, academic | 21 | 2 | 20 | $1,084 | $429 | $1,671 |

Under regular academic coverage add $90 program administration, two $40 classes and twelve $8 audit charges to $562. Starting with $1,800 leaves a $173 shortfall after turnover and administration. The $2,100 still owed then brings settled cash to $1,927. With same-day settlement this scenario needs no advance. Additional hours and materials cost $256 for eight more audits, or $32 each. The full mission of auditing every episode still falls short by one. A two-hour terminal outage reduces regular academic audits from 12 to 8. At sixteen early requests, unchanged baseline academic staffing leaves three files unposted. Extending coverage posts all 28 in that scenario but increases the advance from $192 to $432.

**Board challenge.** Which group waits when office time is protected? Trace the visit with the latest readiness. A low spending total can reflect work left undone. The exercise has no access or demographic attributes from which to infer equity. Confirm staffing availability, allowable funding, data governance and payment arrangements before translating this hypothetical comparison.

## Inspect or rerun

From continuation/center run `python3 -Bm unittest discover -v` to rebuild all outputs in a fresh temporary directory and independently reconcile occupancy minutes, source links and charges. Run `python3 -B run.py --output /path/to/new/folder` to save a separate set. Python 3.9+ standard library. Review [the frozen rules](protocol.md) and [ward definitions](../operations/README.md). Source files are [episode times](../operations/HA-03/episodes.csv), [room counts](../operations/HA-03/census.csv) and [accounts](../operations/HA-03/accounts.csv).

- [Decisions](results/decisions.csv) contains 256 scenarios. Read the seven fields of setting in order as early volume, roster, route metres, bed reserve, academic flag, extra hours per day and outage minutes. Lag days is the separate payment term. Boarders count unplaced requests at midnight. Busy minutes cover the office only. Maximum delay runs from room readiness to posting among completed posts. Pending includes all files through final release, including any release after office close.
- [Tasks](results/tasks.csv) is keyed by setting, visit and job. Both lags use identical activity. Start and end are absolute minutes from first midnight. Job-level materials are included in office costs. Do not add these twice.
- [Cash](results/cash.csv) preserves event days 0, 1, 30 and 31, omitting intervening days with no flows. Shift expenses and kits use shift start day. Negative balances quantify the needed bridge. No advance is actually added. This ignores subsequent operating days, so settled cash describes only this cohort.

**Integration limits.** This is a one-way replay. The ward determines office work. Office congestion cannot alter placement, discharge or payment rates. No linkage to the separate outpatient population, operating room, actual research subjects, student attendance, grant portfolio or payer records has been inferred. Broader integration requires a common lawful encounter and resource model, collision checks across departments, tested cross-day feedback and validation against approved observations. These costs omit clinical staffing and patient services. They cannot establish hospital margin or deployment readiness.
