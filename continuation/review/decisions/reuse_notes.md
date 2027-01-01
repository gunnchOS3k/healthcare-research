# Does an apparent second result come from the same inputs?

[Compare candidates](index.html) · [Design](reuse_design.md) · [Pair totals](reuse.csv) · [File intersections](matches.csv) · [File index](assets.csv) · [New worked comparisons](followups.csv)

**Private review, 1 January 2027 UTC.** The expanded check found 91 candidate pairs with file matches after dropping shared project IDs. In 80 of those pairs the registration lists had no project in common. Narrowing the check to original assignments or full result tables retains eight pairs, including six with no common ID. These are prompts to inspect reuse. They cannot establish duplicate publication, an independent sample, a finding or a reason to drop a study.

## Eight priority reviews

| Candidate pairs | Evidence after shared IDs are excluded | Question for a human reviewer |
|---|---|---|
| A02 / G02, G02 / G05, G02 / G18 | HA-03 and HA-04 share discharges.csv. HA-03, HA-04 and FS-02 use the same [544-row output](../ward_chain/results/comparison.csv). | Are distinct outcomes and designs needed, or should one common ward experiment cover these components? Keep the common comparator visible. Never count this table as three independent replications. |
| D01 / D02, D01 / G09, D02 / G15, G09 / G15 | PH-02 and CP-01 share tracts.csv. Two pairs also have an ID in common. | Compare geography, reference period, denominators and program decision before combining. A shared geographic frame cannot show that the same households had both experiences. |
| E03 / G18 | HI-01 and HI-02 share visits.csv. | Can message identification and stale capacity be varied separately? Recovering an encounter record cannot establish that a destination is staffed and available. |

In the ward example row 294 ends the reserve comparison and begins the task-duration comparison. Row 295 ends that comparison and begins the cleaning test. The first and third exercises report **wait**, while the middle reports **departure advance**. Converting a departure improvement to wait saved one-for-one would be incorrect. Check units and reference settings on the original rows. Row numbers in the [120-case index](cases.csv) include the header.

## Check the priority matches

Inspect [same ward, different outcomes](../shared_ward/README.md), [same tracts, different objectives](../shared_tracts/decisions.md) and [same visits, different questions](../shared_visits/README.md). Each is a proposal for human review. The earlier private snapshot b2e50a0a found 69 pairs under the broad screen, including 62 without a shared ID, from 34 practice archives. The expanded packet set adds flagged pairs through shared instructional materials. The same eight priority pairs and three shared-result pairs persist. Use paths and full hashes when comparing revisions since file numbering can change.

## Read the files

1. Find both IDs in reuse.csv. Shared projects are removed from **both** candidate lists before comparing the remaining content. The input and result columns count different matched contents within their respective classes. The assignment_only column counts just inputs present in the original practice kits on both sides. These columns overlap.
2. Find the pair in matches.csv. The 763 rows are supporting pairs of locations. Several can support the same signal. All matches in this snapshot were identical at the byte level, including those checked for CSV transport differences.
3. Look up each ref in assets.csv for its project, exact path and archive member. There are 801 project and file combinations covering 533 distinct locations and 349 distinct byte strings. The 170 original data assignments omit one Markdown file from the [171-input catalog](../../catalog/inputs.csv). Supplemental practice contributes 492 project and file combinations across 71 archives. There are 120 primary and 19 supplemental table entries.
4. Check the actual design before any judgment. For example a combined teaching packet can supply several exercises with one archive. Identical contents in that archive can appear as several project attachments. A shared packet alone does not indicate use of its entire contents. The narrow check deliberately sets those packet-only matches aside.
5. Record data owner, exact scope, comparator, denominator, contribution and reuse permission separately for each publication decision. Keep proposed byline order provisional and hold release. The screen checks complete local files. It cannot recognize transformed subsets, different extracts of the same underlying records or shared narrative. Independent review of all work remains necessary.

Regenerate locally from this folder with python3 -B map.py --write after reviewing changes to the source exercises. Run python3 -B -m unittest discover -v for a reverse check that groups files before finding eligible pairs. Preserve the previous checkpoint before rebuilding.
