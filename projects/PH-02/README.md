# PH-02 · Digital access across Northwest Indiana

A community health team can visit ten neighborhoods to learn about barriers to digital services. Which places appear on a list using both device availability and broadband subscription? Would a single measure miss any?

**Main finding** Lake County tracts 304 and 123 enter the joint top ten although neither reaches either individual top ten. Across Lake, Porter and LaPorte counties, 65 of 201 populated tracts exceed both regional gap rates. Only nine do so when both local rates move down by their approximate margins. Treat this as a prompt for local investigation.

| Start here | Purpose |
| --- | --- |
| [Decision memo](memo.md) | What to investigate, who might be missed and how to verify |
| [Seven-step guide](learn.md) and [Python starter](starter.py) | Calculate a tract by hand, build a spreadsheet atlas and automate the ranking |
| [Independent brief](challenge.md) and [worked key](answers.md) | Rebuild using only the extract, then test a new definition |
| [D01 working manuscript](D01.md) | Research question, methods, tables, interpretation and sources |

## Denominator guide

The input is [tracts.csv](tracts.csv). This is a selected set of public 2020–2024 American Community Survey five-year estimates with 2024 Census internal points. Each row represents one census tract. The common denominator is **households in that tract**. The national summary files put E or M before the three digits. For example B28001_E011 is B28001_011E in the API. E denotes a count estimate and M its 90% margin in households.

| Columns in the extract | Interpretation |
| --- | --- |
| A–D | GEO_ID, display name, latitude and longitude in degrees. Keep the full ID as text because names repeat across counties. |
| E–H | B28001 lines 001 and 011, all households and those with no computer, each followed by its margin. Smartphones count as devices. |
| I–L | B28002 lines 001 and 004, all households and those subscribing to broadband of any type, with margins. Count the complementary group as I minus K. |
| M–P | B28001 and B28002 line 006 with margins, smartphone as sole device and cellular data as sole subscription respectively. Reserved for a transfer exercise. |
| Q–S | B28002 estimates 003, 012 and 013. Dial-up alone, access without a subscription and no internet access sum to the broadband gap. |

A household with cellular data alone has a broadband subscription in the main analysis. A household with a smartphone alone has a computing device. Neither measure captures usability, affordability, connection quality, service availability at an address or care received.

## Reproduce offline

Use Python 3.9 or later. Open Terminal in PH-02. No extra packages or network requests are needed. Write to a fresh directory to preserve the reference outputs.

```sh
python3 -B run.py --output my-results
python3 -B -m unittest discover -v
```

[run.py](run.py) defaults to tracts.csv and results. Use `--input path/to/tracts.csv` to read a separate copy. The [tests](test_atlas.py) check the source fingerprint, geographic coverage, invalid inputs, both margin formulas, bounds, ties, rankings and byte-for-byte output reproduction.

## Reading the atlas

- [Coverage](results/coverage.csv) records all 206 tract IDs. Five zero-denominator rows have no percentage.
- [Regional summary](results/regions.csv) reports totals, the two household-weighted percentages and tract counts above both regional benchmarks. A field ending in households counts all households in the corresponding set of tracts.
- [Atlas](results/atlas.csv) gives each populated tract's coordinates, counts, percentage margins, ratio fallback flags, logical limits on overlap, percentages, joint scores and ranks. Sort by point_joint_rank with 1 first. For a point map, plot longitude horizontally and latitude vertically. The studio offers a regional map with a northern Lake County inset.
- [Sensitivity](results/sensitivity.csv) compares 27 lists across indicator choice, endpoint view and list size. same_rule_point counts IDs retained versus the point list for that rule. joint_point compares against the joint point list. same_view_joint compares against the joint list in the same view.

A larger score means both local gaps are larger relative to the regional benchmarks. A score above 1 flags a tract where both are elevated. The score is dimensionless. It is never a household percentage. Two separate counts cannot identify the households with both conditions.

## Rebuild from the original public sources

This optional step is separate from the offline exercise. Download the unmodified [B28001 table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28001.dat), [B28002 table](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b28002.dat), [geography labels](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/Geos20245YR.txt) and [Indiana tract Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_tracts_18.txt). Store those four files in a separate folder named census inside a practice copy. Keep the original filenames. [extract.py](extract.py) validates each SHA-256 digest before joining all four sources.

```sh
python3 -B extract.py census/acsdt5y2024-b28001.dat census/acsdt5y2024-b28002.dat census/Geos20245YR.txt census/2024_gaz_tracts_18.txt --output rebuilt
python3 -B run.py --input rebuilt/tracts.csv --output rebuilt/results
```

The extract selects full IDs starting with 1400000US and county code 18089, 18127 or 18091. The Gazetteer key is the 11-digit tract suffix. The resulting identifiers and coordinates agree with PH-01. The bundled extract has SHA-256 `4ec9a90526744afb07efa08e495203ae8575613dfebb1c59e8875c07b97a08e2`. Review changes to release files before accepting new digests.

## Source checks

Consult the Census [computer table dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28001.html), [internet table dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B28002.html) and [margin guidance on pages 3 and 4](https://www2.census.gov/programs-surveys/acs/tech_docs/statistical_testing/2024_Instructions_for_Stat_Testing_ACS.pdf). The two endpoint views are sensitivity exercises with fixed benchmarks. ACS estimates alone cannot identify individual circumstances or establish clinical outcomes.
