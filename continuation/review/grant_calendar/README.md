# RA-02 · What can the committee promise before reviewer availability is known?

**Private synthetic practice.** At $130,000 internally and 84 coordinator hours per month, the original timely choice BCEG can absorb a reviewer conflict or an absence separately by moving G. When those constraints occur together, no calendar works for BCEG. ACDF then leads the source ranking. This exercise independently checks synthetic schedules in Python. The source workbook was untouched. Native Excel execution and human assessment remain outstanding.

## Separate hours from reviewer seats

Every project uses all its startup hours within one eligible month. Reviewer X covers access or workforce and Y covers operations, informatics or methods. Either can take one eligible file per month. The committee considers Y's recusal from B and X's absence in month 1. These invented conditions are independent of the existing dollar and hour caps.

| Timely files, original ceilings | Feasible selections | Leading selection | Start schedule | Hours by month |
|---|---:|---|---|---|
| Original coordinator test | 136 | BCEG | B1 C2 E3 G1 | 78, 56, 50 |
| Both reviewers present | 136 | BCEG | B1 C2 E3 G1 | 78, 56, 50 |
| Y recused from B | 136 | BCEG | B1 C2 E3 G2 | 52, 82, 50 |
| X absent in month 1 | 136 | BCEG | B1 C2 E3 G2 | 52, 82, 50 |
| Both restrictions | 112 | ACDF | A1 C2 D3 F3 | 54, 56, 66 |
| Y absent in month 1 and recused from B | 122 | BCEG | B1 C2 E3 G2 | 52, 82, 50 |

The empty selection is included. B and G must start by month 2. With Y recused from B, only X can review either proposal. X's month-one absence leaves just one eligible seat before the deadline. Even two separate months of unused coordinator hours cannot supply another reviewer seat. The [conflict table](results/certificates.csv) shows each of the four possible timely BCEG hour allocations under all five review conditions. A positive shortage names a subset that needs more seats than it can access. A dash after an ID means no witness was assigned.

ACDF costs $128,000 internally, which leaves $2,000 uncommitted. ACDF’s nominal award total is $755,000, compared with $770,000 for the original $127,000 selection. Both cover five priorities. The ranking counts distinct priorities, then higher nominal award value, lower internal spending and alphabetical order. The nominal amounts cannot establish income, funding prospects or a financial return.

## Decide how much to fix in advance

The [commitment exercise](results/commitments.csv) crosses the eight readiness patterns with five reviewer rules. Every commitment must work across all 40 states. No probabilities are assigned. In each row, the office may change only the details it has yet to fix after learning the complete state before month one.

| Fixed before availability is known | Selections surviving all states | Leading plan | Internal dollars | Nominal award |
|---|---:|---|---:|---:|
| Projects | 94 | ACDF | $128,000 | $755,000 |
| Projects and months | 94 | ACDF | $128,000 | $755,000 |
| Projects, months and reviewers | 56 | CEFG | $117,000 | $685,000 |

For ACDF fix A1 C2 D3 F3. A can use either X or Y in month one, C uses Y in month two, and D and F use X and Y respectively in month three. Depending on the month-one absence, A requires a different reviewer. The binding seat assignment for CEFG avoids month one entirely. C and G use Y and X in month two for 82 coordinator hours. E and F use X and Y in month three for 80 hours. Fixing reviewers in advance changes the top nominal amount by $70,000 while reducing the associated internal budget by $11,000. This comparison describes the exercise's ranking only.

## Try a deadline challenge

1. With no files late, start from the first BCEG row. How does moving G alone solve the recusal? Check the month-two hours and the reviewer names.
2. Now delay B and C together by one month. Could any reviewer pairing rescue BCEG at 84 hours? Would the source ceiling of 100 hours suffice?
3. Suppose both X and Y may individually be absent in month one, though never together. Why can a named commitment for proposal A still fail? Find one schedule covering all five priorities that avoids this uncertainty.

<details>
<summary>Check your answer</summary>

Move G from month 1 to 2. Under recusal alone assign B to X in month 1. C uses Y and G uses X in month 2, where 56 + 26 = 82 hours fit. Delaying B and C together forces 52 + 56 = 108 hours in month 2, exceeding both coordinator ceilings even before considering G. A requires month 1. Each fixed name fails in the state where that person is absent. The CEFG schedule above avoids that exposure. Verify all states using the [120 witness rows](results/witnesses.csv).

</details>

## Reproduce

The [design](design.md), [freeze time](frozen.txt) and [input hashes](inputs.sha256) precede execution. The [576 decisions](results/decisions.csv) retain the source budgets, hour ceilings and delay patterns. Calendars count distinct project and month selections. Assignments additionally count reviewer combinations. In the coordinator control, each calendar counts once. The previous-calendar field reports whether the original first allocation remains feasible, requires new months or loses its selection entirely. Codes use the project letter followed by a month or reviewer letter. Use [the original inputs](../../../projects/RA-02/proposals.csv) to look up titles and deadlines.

From this directory use Python 3.9 or later with the standard library and a new output directory.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

[Controls](results/controls.csv) recovered all 2,246 original feasible selection rows, 24 calendar decisions and the two comparable indivisible supplement settings. [Five checks](checks.txt) include a separate month-by-month seat permutation search and exact regeneration. Both implementations share the same developer and synthetic inputs. The exercise does not price review, test actual expertise, combine revision histories across projects or simulate information arriving after commitment. It supplies no institutional approval or independent operational validation.
