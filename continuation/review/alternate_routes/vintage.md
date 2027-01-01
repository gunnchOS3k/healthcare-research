# D02 • Which date starts the two-year test?

**Hold the alternative route.** The [CDC editorial policy](https://www.cdc.gov/pcd/about_the_journal/editorial_policy.htm) asks for the most current data and describes a two-year expectation. The linked page does not settle how to date a multiyear survey for this particular study. No calendar calculation is an acceptance decision.

| Date convention for the same source | Two-year anniversary | As of 1 January 2027 |
| --- | --- | --- |
| End of 2020–2024 survey years, using 31 December 2024 | 31 December 2026 | One day beyond |
| Announced public release of 29 January 2026 | 29 January 2028 | 393 days before |

[Announcement](https://www.census.gov/newsroom/press-releases/2026/embargo-acs-5-year-estimates.html) · [Exact dates](dates.csv) · [Checked areas](areas.csv)

**The next estimates are scheduled, not verified as released.** On the check date the [Census release page](https://www.census.gov/programs-surveys/acs/news/data-releases/2025/release.html) lists 21 January 2027 for both the 2021–2025 five-year estimates and variance replicates. Verify the actual files and documentation when available. No monitoring job is configured. The old and new five-year windows share four years. Treat a future rerun as a replacement vintage sensitivity check. Do not infer a time trend from overlapping surveys. See [Census comparison guidance](https://www.census.gov/programs-surveys/acs/guidance/comparing-acs-data.html).

## What is verified now

Reconciled all four places and all 16 size rows against the frozen PH-01 area summary, using integer estimates and eight displayed percentage decimals. Keep Chicago as a separate city comparison. The three Indiana counties sum to 307,402 households, including 18,435 with no vehicle. There are 206 tract records and 201 positive denominators. An initial negative test showed that dropping a zero-household tract did not change county totals. The checker now requires the complete geographic key set. The historical control is the local [matching vehicle table](../../community/vehicles.csv). This duplicate is an integrity check only. It is not independent evidence of a correct geographic universe.

## Refresh without altering the original

1. In a separate private folder record edition, release date, public source address, dictionary, exact extraction rule and digest. Inspect B08201 household total, no-vehicle universe, all size strata, margins and any status sentinels against that edition. Check current Gazetteer identifiers, coordinates, county boundaries and split or merged tracts. Keep any legitimate geography changes in a separate record.
2. Prepare three CSVs with the same field names as the historical [households](../../../projects/PH-01/households.csv), [strata](../../../projects/PH-01/sizes.csv) and [tracts](../../../projects/PH-01/tracts.csv). Add an independently derived frame.csv with one GEO_ID per expected tract from that edition. Do not generate the control by copying the table being tested. The identity check detects dropped zero-count units only if the independent list is complete.
3. Run `python3 -B vintage.py --inspect /path/to/separate/folder`. It reads those files and prints a summary. It never replaces official output. Reconcile any count mismatch with the new dictionary and independent extracts before continuing. A failed equality could reflect legitimate suppression, rounding or boundary differences. Do not edit data to force a match.
4. Re-estimate margins and the common size weights, recompute coverage and waiting thresholds in a separate version and assess access with verified service schedules and final walking connections. Check eligibility, community relevance and a genuine prevention endpoint. The structural checker alone does not calculate those outcomes, validate location accuracy or determine journal fit.
