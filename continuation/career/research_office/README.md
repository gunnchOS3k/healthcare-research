# The research office at quarter close

**Board question.** Can the office forward a $2,500 archive-indexing request for a separate funding decision? Explain how a balanced controller statement might still require a hold.

**[Download the first-attempt packet](results/Practice.zip)** and extract it privately. Open START.md before the numbered folders. The packet includes the original fictional proposals and limits, opening assignments, staged updates, controller statements, two blank worksheets, a briefing outline and an optional practice log. Allow 42 minutes. A partner can release the four folders in order. In solo practice the timing is voluntary.

For a first attempt stop here. Keep a personal copy of each decision as it stood before the next update.

---

## Reviewer guide

[Worked answer and scoring](key.md) · [Pre-run design](design.md) · [Learner directions](case/START.md) · [Response outline](case/board.md)

The original calendar settles which four projects start. This exercise follows the same four reservations through a fictional post-award quarter. Review 2 balances to the dollar across the office, yet a $1,400 posting sits on the wrong project. Review 3 passes both referral checks with $400 left after the quote. Later evidence revises that margin to a $1,300 shortfall. The original recommendation remains in the record.

|Question|Record|
|---|---|
|Which version did the office know?|[Four reviews with both dates](results/decisions.csv) and [every visible transmission by review](results/feed.csv)|
|Which amounts moved?|[Sixteen project balances](results/accounts.csv) and [changes since the preceding cut](results/changes.csv)|
|What changes the referral?|[Three incorrect controls and the final-price boundary](results/challenges.csv)|
|Which original results survive?|[Twenty-seven linked control rows](results/controls.csv)|

“Exposure” in the tables means posted plus open. Headroom also protects pending additions. Funds shown as available under the exercise rules describe a planning envelope. No cash movement, sponsor determination, eligibility ruling, documented approval or actual account adjustment is represented.

## Original evidence and scope

* The [proposal inputs](../../../projects/RA-02/proposals.csv), [calendar decision](../../../projects/RA-02/results/decisions.csv) and [workbook](../../../projects/RA-02/Grant-budget.xlsx) agree on the opening plan. The reader checks the stored worksheet values in B8:K8, proposal and start rows 13–20, capacity rows 25–27 and the priority table. It also reconstructs the [2,246 retained schedules](../../../projects/RA-02/results/feasible.csv) and checks the archived LibreOffice Calc readbacks and original and restored baselines. See the [prior application record](../../audit/desktop/README.md). No application was opened here. Native Excel, live prompts and workbook interaction remain unverified.
* The [original fixed-selection stress](../../../projects/RA-02/results/stress.csv) and the [split-start extension](../../extensions/ops/README.md) change what can start. The lab copy matches all 18 extension rows. The crosswalk recalculates totals for the six base rows that retain original hours. The other extension rows alter project work requirements.
* The [reviewer exercise](../../review/grant_calendar/README.md) and the [common-opening exercise](../../review/reading_g13/README.md) use their own constraints. The crosswalk checks selected plans, comparable dollars, and the supplied example schedule. It retains prior scenario counts as source values. The tests independently search the original timely $130,000/84-hour portfolio problem. They do not reoptimize all earlier variants.
* No staff, dates, researcher identities or funding amounts are linked to the [separate office simulations](../../researchoffice/README.md) or the academic center. No professional experience, personal contribution or meeting is attributed. This private exercise supports practice only. All decision rules and downstream events are invented. Actual use would require verified documents and appropriate human authority.

## Offline check

From this folder, use Python 3.10 or later with the standard library including SQLite. Choose a fresh path for a replay. The packet can be used without Python or the surrounding repository. The source verification requires the adjacent original files.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run.py fresh
diff -r results fresh
shasum -a 256 -c proof.sha256
```

[Reconstruction](run.py) · [Tests](test_office.py) · [Dated results](checks.txt) · [Freeze](frozen.txt). A separate in-memory account query works from the learner packet alone and checks each project against the sequential calculation. Tests also cover alternative prices, look-ahead, broken references, duplicate events, source timing, discrepancies and byte regeneration. Both calculations use the same fictional data. Independent human assessment remains open.
