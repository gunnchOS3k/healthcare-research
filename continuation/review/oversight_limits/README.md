# What can an oversight check miss?

**[Open the twelve tabletop cases](results/cases.html)** · [Reviewer rubric and escalation matrix](playbook.md) · [Seven stages](lesson.md) · [Input-only practice packet](results/practice.zip) · [Worked answers](key.md)

Private educational exercises • 1 January 2027 UTC • AI-assisted. Briefs, cards and decision entries are fictional. Read each as a separate test. Nobody used or evaluated a live assistant. No record establishes personal responsibility or approval outside the exercise.

## AI-04 • Four wrong actions, two internally consistent

[Scored task set](results/scored_tasks.csv) · [Factual error log](results/factual_log.csv) · [Recommendation bounds](results/brief_audit.csv) · [Attaining allocations](results/allocations.csv)

The register calls for review at a late fraction of **at least 20%**. Across twelve briefs, 38 of 48 fields agree with the register. Eight briefs have a defect. Ten fields differ, comprising three counts, three scope qualifications and four decisions. D01 and D08 recommend the action implied by their own incorrect figures. An internal arithmetic check therefore misses two of the four wrong actions. D09 inflates a pilot to complete coverage despite matching counts. Correct counts cannot recover that qualification.

What if a late label belonged in the other area? Each hypothetical exchange moves one late label one way and one on-time label the other way in the same month. It preserves both scheduled counts and the combined monthly late count. These alternatives never change the original factual log.

| Exchanges across all months, at most | Minimum wrong | Maximum wrong | Wrong under every allocation | Could be wrong individually |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 4 | 4 | 4 | 4 |
| 1 | 3 | 5 | 2 | 5 |
| 2 | 2 | 5 | 2 | 6 |
| 6 | 2 | 6 | 1 | 8 |

At one exchange D08 can fall from 19/95 to 18/95, making its monitor action consistent. Instead, D10 can fall from 22/110 to 21/110, making its review action wrong. Those changes use different months. At two exchanges, six separate rows can each be wrong in some scenario, yet only five can be wrong together. The calculation preserves that shared budget. Positive month entries in the allocation file add late labels in East and subtract in West. No reassignment is asserted to have occurred.

## AI-05 • Agreement can cost a review elsewhere

[Review comparison](results/routing.csv) · [Case decisions](results/tabletop.csv) · [Source-check cost stress](results/source_cost.csv)

The first reader misses six faulty briefs, including three high-priority cases, and holds one correct brief. Preserve all original holds. Among the nine remaining cases, give high priority precedence. In the visible-cue order, prioritize a missing scope or internal contradiction within each priority group. No reference labels are available when ordering.

| Specialist plan under 28 additional minutes | Reads | Minutes used | High-priority misses | Total misses | Clean holds |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cards alone | 7 | 28 | 1 | 2 | 1 |
| Confirm agreements at two minutes | 5 | 24 | 0 | 2 | 1 |
| Confirm agreements at four minutes | 4 | 24 | 0 | 3 | 1 |
| Confirm agreements at eight minutes | 3 | 28 | 1 | 4 | 1 |

D11 passes both cards despite contradicting the registered rule. At four minutes per confirmation the extra check catches it. Routine D03 and D06 then fall outside the funded reads. D09 escapes both plans. Four unspent minutes cannot guarantee the next card and possible confirmation. Under this budget, changing the order from priority alone to visible cues **does not alter** the specialist totals at zero or four minutes per confirmation. Zero denotes cards alone. A source comparison is deterministic here. It cannot establish human reliability. Unread approvals count as unverified, and misses are counted against the frozen script.

## HG-05 • A reason is insufficient evidence of a revision

[Blank decision record](results/decision_record.csv) · [Data use audit](results/data_use.csv) · [Ledger comparison](results/ledger.csv) · [One-history recovery](results/recovery.csv)

Five entries meet the four original documentary conditions. Of these, D02, D10 and D12 are accepted and match the registered source. D01 and D08 are marked corrected for a figure. A count-only replacement leaves both actions wrong. Recomputing the action after replacement raises **conditional matches from three to five**. In both conventions, **two documented corrections still lack revised outputs**. The seven earlier documentary failures remain outside this calculation. No secondary review or approval has been supplied.

The ledger was created independently of the cards. For example D10 has a first-reader hold and an accept entry. Matching IDs and periods allow a counterfactual comparison. They cannot establish that someone resolved the hold. Never overwrite either record.

If M04 and M05 history are temporarily absent, restoring M04 first brings the documentary count to four. Restoring M05 instead also gives four. Under count-only repair, choosing M05 raises conditional matches from two to three because M05 supports a matching acceptance while M04 supports an unverified correction. This is a hindsight comparison using the retained histories. It gives no permission to recover external records.

## Reproduce and examine the limits

The [design](design.md) and [input hashes](inputs.sha256) precede the extensions. [Independent control reconstruction](results/controls.csv) matches all 26 historical summaries, 276 detailed rows and 26 copied lab rows. [Separate calculations](independent.py) enumerate 8,989 distinct exchange vectors, compare all 96 cost and routing settings against affordable queue prefixes and check 14 ledger states and 90 recovery plans against explicit record sets. [Ten tests](test_oversight.py) cover immutable inputs, no hidden routing lookahead, budget limits, package contents and a temporary byte-identical rebuild. See [verification](verification.txt). Workbook structure was checked locally. No user-interface study was performed.

From this directory run with Python 3.10+ and the standard library. Use an unused name for a separate rebuild.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```

For any new evaluation, require an authorized administrative use case, source provenance, a held-out task bank with independent labels, documented reviewer roles, actual effort and disagreement records, a separately reconciled correction history and human oversight. Recheck scope and permissions before accessing data. No accuracy estimate, confirmed governance status, authorship, submission or deployment follows.
