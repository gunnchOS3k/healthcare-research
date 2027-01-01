# Check the evidence before advancing a claim

[Open the private review page](index.html) · [Fifty research decisions](questions.csv) · [All case links](edges.csv) · [Every pair of candidates](pairs.csv) · [All 120 exercises](cases.csv)

This 1 January 2027 UTC review covers every registered candidate. It connects each proposed question to a reproducible worked contrast in each related project. It is an internal review aid. No manuscript text was generated or revised here. The proposed order remains Jordan A. McGee then Edmund Gunn, Jr., subject to qualifying human contributions and final approval.

1. Choose a candidate by ID or filter by ID, topic, related project or outlet. Select a suggested neighboring question to check that the planned studies would answer distinct questions.
2. Follow the link to the exact pair, keeping all other displayed controls fixed. Download the source table and check the two data rows. Row one is the header. A result may come from a small synthetic exercise. The role of that exercise in the proposed paper still requires judgment.
3. Compare the question with the proposed stopping condition. Inspect the source files, units and denominators before treating overlapping work as independent. A shared project is a prompt for review. Separate folders may still refer to the same data, people, exercises or decisions.
4. Check primary sources, methods, planned estimand, venue requirements, AI assistance and authorship with the review team. The reading room contains provisional leads and explicit exclusions. The policy screen records the earlier checks. Use the more recent focused review where available. All fifty remain on hold.

## How the files were assembled

[Research boundaries](boundaries.tsv) are proposed working judgments, separately editable from [the original register](../../inputs/handoff/control/papers_50.csv). The comparator in that file is a deliberately chosen neighboring question. It need not share a study ID. Intersections in pairs.csv are exhaustive across unordered pairs. Exclusive IDs in questions.csv indicate uniqueness within this register only. A shared folder can group unrelated cases. Six stand-alone cases have no assigned candidate and appear only in cases.csv and the study room.

The table hash in each link identifies a whole CSV. The reported difference is the second stored value minus the first in that table's units and precision. It is descriptive. It supplies no confidence interval, production forecast or valid estimate of a real program effect. Links from both directions in the project and paper registries must agree. The generator fails if the selected metric, exact difference, source row, project or target outlet does not reconcile.

Run from this directory with Python 3. The default is read-only. After preserving edits and intentionally updating mappings, use the write option to regenerate derived tables and the offline page. The browser check is [recorded separately](../../audit/candidates.cjs).

```sh
python3 -B map.py
python3 -B -m unittest -v
```

## Overlap review result

Of 1,225 pairs, 79 share at least one project ID. Another 67 use a common analysis directory without sharing a registered ID. Fourteen candidates have no exclusive project. A shared repository structure does not demonstrate duplication, and a different directory cannot establish independence. For review, compare question, service definitions, observation dates, denominators, inputs and intended contribution before choosing separate or combined reporting. [See the intersections](pairs.csv).

## File-level review, 1 January 2027 UTC

[Cross-project checks](reuse_notes.md) compare full tables and inputs after shared project IDs are removed. Inspect the eight priority pairs and the weaker matches from combined practice packets separately. The [new worked examples](followups.csv) supplement the existing 174 registered links without replacing any project or merging any candidates. The candidate screen links the updated sources, venue checks and practice packets where available.
