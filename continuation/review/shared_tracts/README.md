# Shared tracts | when two lists count the same area

Private research audit, 1 January 2027 UTC. [Human review table](decisions.md) · [Five venue checks](routes.md) · [Prior design and Census definitions](design.md) · [Four original flags and two controls](results/reuse.csv)

**The original ten-tract lists share seven areas.** If a reviewer counts estimated households in those tracts with either a digital gap or no available vehicle, the PH-02 original list exceeds CP-01’s equal-rate list by **117 to 621** under the fixed estimates. Subtracting the extremes of two separately evaluated lists instead gives −855 to +1,593. That loose calculation allows the same tract to take two contradictory values.

This is a new diagnostic yardstick. The digital gap X requires both no computer and no broadband subscription. A household with X or no vehicle V counts once. That comparison favors large tracts and assumes complete enumeration of listed areas. It cannot measure the merits of the original consultation or digital outreach objectives.

## Follow the evidence

- [Eight archive locations](results/assignments.csv) show the same digital bytes in PH-02 and CP-01 assignments and the supplemental PH-01 device file. The vehicle extract also occurs in CP-01, CP-02, PH-01 and the PH-01 supplement. The supplemental cross-table extract supplies the separate digital algebra. Repeated locations add no independent evidence.
- [Scoped pair checks](results/reuse.csv) compare original assignments of these four projects before and after dropping shared project IDs. The four flagged pairs retain the same single digital file. Two have another path to it through the PH-01 supplement. All six pairs have zero complete result matches after removal in this screen. That says nothing about unreviewed transformations or repeated narrative.
- [Designated comparisons](results/illustrations.csv) reveal an important distinction. The PH-02 illustration at rows 544–545 measures worst regret 792 to 724 in **Marion County**. CP-01 rows 8–9 cover 4,474 versus 4,838 estimated households in **Northwest Indiana**. The [frames](results/geographies.csv) share no tract IDs. Marion is a second area from the same ACS release. PH-01 tests one feasible appointment start versus zero, and a supplemental return choice of 160 versus 105 minutes. CP-02 compares distinct planning units 4,664 versus 4,707. Neither timetable contrast is a tract outcome.
- [Seven historical Northwest lists](results/lists.csv) all draw on the same 201 positive-household areas out of 206, with 307,402 total estimated households. The earlier survey work derives X = 13,269, and V totals 18,435. This audit reproduces X two ways and checks the [existing 206 bounds](../travel_access/results/tracts.csv). No new microdata, survey, travel, partner or affiliation information was collected.

## A reversal that survives equal county totals

The 12 cross-project comparisons and two within-project controls appear in [regional bounds](results/regional.csv). All 12 loose intervals include both signs. Only **two of twelve** retain both strict signs after pairing. Those compare CP-01’s affected-count rule against PH-02’s X count or its earlier Northwest minimax hedge. The two within-project controls also reverse. No sign tests or scenario frequencies here estimate probabilities.

Hold the hypothetical common X-and-V overlap at 3,818 in Lake, 613 in LaPorte and 637 in Porter. These total 5,068. They are the rounded-down midpoints of feasible county ranges, with no claim of empirical likelihood. In each comparison both possible allocations respect all tract margins and those same county totals.

| Fixed left / right lists | Shared areas | Left and right totals at smallest difference | Left and right totals at largest difference | Sharp difference |
|---|---:|---:|---:|---:|
| Original / equal rates | 7 | 2,042 and 1,925 | 2,445 and 1,824 | +117 to +621 |
| X count / affected counts | 5 | 3,187 and 4,259 | 3,789 and 3,587 | −1,072 to +202 |
| Northwest minimax / affected counts | 5 | 3,185 and 4,259 | 3,662 and 3,593 | −1,074 to +69 |

Each row uses its own extremal constructions. [County checks](results/county.csv) include five fixed levels. The [midpoint ledger](results/midpoint.csv) stores both overlapping counts for each tract, including tract IDs outside either list. For the X count versus affected counts comparison, conditioning only on one regional overlap permits strict reversal for every integer from 471 through 9,736. Outside those totals a strict reversal is impossible under the reduced model. No individual linkage is implied.

## Why these are sharp

For total N and overlap z the four cells are z, X−z, V−z and N−X−V+z. Nonnegativity permits every integer z from max(0,X+V−N) to min(X,V). A tract’s either count is X+V−z. For a difference between two lists, an extra unit of z changes the result by −1 in a left-only tract, +1 in a right-only tract, and zero elsewhere. Count each tract once. In the original comparison shared tracts contribute 972 units of overlap width. Canceling them moves the loose lower endpoint up by 972 and the upper down by 972.

Start at all tract minima. For a fixed regional total, place the remaining overlap units in order of smallest coefficient first for the lower endpoint. Reverse that order for the upper endpoint. Any solution using a larger coefficient while a smaller one remains available can be improved by moving a unit. County limits apply the same proof separately to each county. The independent calculation imposes the total via a multiplier m of −1, 0 or 1. Adding m times the difference between the target and the allocated sum leaves a feasible score unchanged. Optimizing each tract separately then bounds the constrained score. At the last allocated coefficient the bound is attained. The tests compare both solutions at every total and verify small instances by exhaustive enumeration.

These ranges describe missing joint information given fixed estimates. They exclude sampling error, unknown survey covariance and other possible external constraints. No county joint counts were observed. Human survey review, evaluation of added evidence and decisions about reuse remain open.

## Offline restart

Use Python 3.10+ with the standard library in this directory. The original manifest and [local design timestamp](frozen.txt) preceded the computation. The subsequently retained [index subset](scope/) preserves the exact scoped rows, replacing renumberable labels with file and member paths. The separate live check reports any differences from that snapshot when other exercises are linked. Preserve the snapshot if that happens and review revisions separately.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c scope.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
python3 -B scope.py
```

[Verification log](verification.txt) covers 141,932 regional endpoint comparisons, 70 county cases, 5,768 four-cell checks, historical controls and byte regeneration. The implementation and separate arithmetic check share an AI-assisted workflow. Independent human review remains necessary.
