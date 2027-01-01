# When does a ten-tract hedge change the decision?

Private D01 methods and evidence note • 1 January 2027 UTC • AI-assisted, pending independent human review. Preserves [PH-02](../../../../projects/PH-02/) and the [earlier evidence audit](../README.md). No manuscript text, deployment or release authorized by this analysis.

**Decision.** For a ten-tract desk review, the count ranking already comes close to minimizing worst-case missed opportunity in the main scenario. Changing one tract lowers maximum regret by 17 estimated households in northwest Indiana and 68 in Marion County. The respective point costs are two households and one household. The practical value depends on what a team can do per site. If each site can count at most 100 qualifying households, the original region's count ranking already has zero regret at this stress width. No data here measure who would enroll or benefit.

## How to read the test

Suppose ten tracts cost the same to review. X is the estimated number of households in a tract with neither a computing device nor a broadband subscription. For each fixed list, calculate how many more such households a perfectly informed team could have included by choosing ten tracts after the counts were known. The largest such difference across the allowed scenarios is maximum regret. Minimax chooses the list with the smallest maximum regret.

The [design](design.md) and [national source digests](national.sha256) were fixed before acquiring the new comparison data. The original northwest results were known. The [local extract digest](input.sha256) preceded the new calculations. This exploratory geographic check applies the rules without tuning to a separate county in the same state, period and survey. Shared design and measurement errors can persist. Agreement establishes no independent outcome validity.

### Frames and reconciliation

| Region | Published tracts | Excluded for zero households | Households N | No device D | No broadband H | Neither X |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Lake, LaPorte and Porter together | 206 | 5 | 307,402 | 16,438 | 29,304 | 13,269 |
| Marion County | 253 | 1 | 400,432 | 16,465 | 32,917 | 12,967 |

All three original extracts agree on their shared Census fields with the new subset. Every retained original tract matches its household and gap counts and its original joint rank. The earlier two-table overlap upper bound of 16,071 sums tract-level minima of the two gaps. It differs from the regional no-device count of 16,438 because the smaller gap varies by tract. The additional third table still yields the earlier 13,269 under the stated category alignment. All 459 tracts passed the expanded identity checks.

### Primary results

Ten tracts, quarter of each named count margin rounded down, fixed published household totals, nested line constraints. Each cell shows the point total followed by maximum regret, both in estimated households. Smaller regret is preferable under this specific count objective.

| Selection rule | Northwest point | Northwest regret | Marion point | Marion regret |
| --- | ---: | ---: | ---: | ---: |
| Original lower of two regional rate ratios | 1,460 | 1,676 | 1,768 | 1,656 |
| No device count | 2,129 | 812 | 2,176 | 1,076 |
| No device share | 1,271 | 1,800 | 2,152 | 1,109 |
| No broadband count | 1,607 | 1,538 | 1,881 | 1,572 |
| No broadband share | 1,048 | 2,078 | 1,482 | 1,940 |
| Neither share | 1,544 | 1,539 | 2,234 | 1,025 |
| Neither count | 2,280 | 588 | 2,473 | 792 |
| Minimax | 2,278 | 571 | 2,472 | 724 |

The original ratio rule deliberately values two elevated rates. Judging it solely by the number of households places larger tracts at an advantage. The count and minimax rows optimize their respective columns by construction. The informative comparisons are the size of the tradeoff, the replaced tract and the sensitivity to constraints.

* In the northwest, tract 18089011900 leaves with point 184 and interval [150, 205]. Tract 18089020300 enters with 182 and [100, 272]. The minimum selected total actually falls from 1,713 to 1,663. The hedge protects against the opportunity lost by leaving a potentially high-count tract out. A team seeking a guaranteed minimum within this set would instead sort by lower endpoints.
* In Marion, 18097320108 leaves with 174 and [20, 254]. Tract 18097361601 enters with 173 and [109, 233]. The minimum selected total rises from 1,536 to 1,625. The same objective produces a different kind of swap.

### Sensitivity and failure of a universal rule

The [earlier variable-total stress](../envelope/README.md) gave a northwest quarter-width range of 1,576–19,598 for total X. Holding N fixed gives 1,576–19,459 under the basic constraints. Adding the published categories gives 6,617–18,404. The equivalent fixed-N Marion ranges are 927–20,109 and 5,312–18,722. This tightening is conditional on the additional constraints. It supplies no statistical precision estimate.

| Departure from primary scenario | Northwest decrease in worst regret | Northwest point cost | Marion decrease in worst regret | Marion point cost |
| --- | ---: | ---: | ---: | ---: |
| Five slots | 18 | 22 | 0 | 0 |
| Twenty slots | 44 | 15 | 8 | 30 |
| Ten slots, half margin | 65 | 30 | 22 | 4 |
| Ten slots, full margin | 279 | 208 | 179 | 152 |
| Ten slots, quarter margin, basic constraints | 34 | 55 | 108 | 50 |
| Ten slots, quarter margin, cap 100 per tract | 0 | 0 | 80 | 0 |

Each comparison moves from the point X ranking to minimax under the same scenario. With the cap, values are sums of min(X,100). Eighteen northwest and thirteen Marion tracts have lower endpoints of at least 100, so multiple choices guarantee the modeled ceiling. A change of membership among tied capped lists has no intrinsic meaning. At zero width all optimized count regrets vanish. Across the grid, no scenario receives a likelihood or priority based on its results.

## Evidence and restart

* [Methods and hand calculations](methods.md) explains each category, endpoint and optimization step, with links to official definitions and prior optimization work.
* [Frames](tables/frames.csv), [intervals](tables/bounds.csv), [768 decision comparisons](tables/decisions.csv) and [primary adverse scenarios](tables/primary_witness.csv) contain the full results. Each row in the witness table represents a tract in the chosen or competing set. Summing the signed net column within a frame and rule reproduces regret. The interval table covers eligible tracts only. The [extract](tract_counts.csv) retains zero-household records.
* The decision table uses width in units of a published component margin. Minimum and maximum sum each selected list's endpoint values. Point loss compares the list with the best point total. Excess regret subtracts the optimum regret in that setting. Replacements count positions differing from the uncapped count list as a set. Rule letters refer to the frame table above. The [run record](verification.txt) captures the local checks.

From this directory use Python 3.10 or newer with its standard library. The default run performs no downloads or file writes.

```sh
shasum -a 256 -c design.sha256
shasum -a 256 -c input.sha256
shasum -a 256 -c audit.sha256
python3 -B decision.py
python3 -B -m unittest discover -v
```

For a fresh offline output directory, use `python3 -B decision.py --new independent-run` once. For an optional release-level verification, use `python3 -B acquire.py --raw /path/to/three/national/files` or `python3 -B acquire.py --fetch` with internet access. Existing input bytes must match. The acquisition script reads only the three named public files and holds their national contents in memory one at a time. The local historical project files named in design.sha256 must remain in place. Investigate differences before changing any hashes. Keep later variants in a separate version.

## Remaining review and decision gates

1. A survey specialist must confirm comparable categories and survey edits across all three tables, including dial-up, internet access without subscription, smartphone-only households and no-device households with broadband. The earlier matched replicate analysis covers two tables. The third table's covariance remains unresolved. Keep the stress interpretation unless a defensible joint error method is obtained.
2. An independent reviewer should reconstruct the selected lists and extreme cases from source files and check the threshold argument. Current automated tests and hand calculations came from the same AI-assisted analysis. Neither establishes independent human verification.
3. A decision owner must specify whether coverage, concentration, equitable access or a guaranteed minimum matters, and document costs, travel, capacity, eligibility, implementation constraints and what would change the decision. Ten equal-cost sites and a 100-household cap are hypothetical. No approvals or implementation studies are available here.
4. Independent validation needs actual operational outcomes and a justified evaluation design. Any resident contact, record linkage, institutional review, external inquiry or release needs separate authority. Preserve the earlier publisher, public-version, authorship, AI disclosure and approval holds. No human contributions or approvals inferred.
