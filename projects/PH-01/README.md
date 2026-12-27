# PH-01 · Where should a team investigate transportation barriers?

A regional planning group can fund one round of fact-finding. It wants to know where lack of a household vehicle might matter for clinic travel and how a longer shuttle wait might change the answer. The first question uses public estimates. The second uses invented destinations and trips.

**Start with a prediction.** Would Porter or LaPorte County come first if you considered the total number of households without a vehicle? What if you used their share of households? Read the [learning guide](learn.md) before opening the answers.

| Your task | Open |
| --- | --- |
| Recalculate the numbers on paper or in a spreadsheet | [Guided rebuild](learn.md) and [Python scaffold](starter.py) |
| Work alone from three raw tables | [Independent assignment](challenge.md) |
| Check a discrepancy or prepare an oral defense | [Worked solutions](answers.md) |
| Advise the planning group | [Decision memo](memo.md) |
| Review the research design, results and limits | [D02 working manuscript](D02.md) |

## Data dictionary

The public source is the [2020–2024 American Community Survey, table B08201](https://api.census.gov/data/2024/acs/acs5/groups/B08201.html). Estimates cover households over five years. Keep geographic identifiers as text.

- [Households](households.csv) contains Chicago city and Lake, Porter and LaPorte counties in Indiana. The E001 and E002 suffixes identify all households and those with no vehicle available. M001 and M002 are their 90% margins of error in households. The full release uses the prefix B08201.
- [Sizes](sizes.csv) splits each area into one-, two-, three- and four-or-more-person households. Each row retains total households, households without a vehicle and both margins. These come from estimate/margin pairs 007/008, 013/014, 019/020 and 025/026.
- [Tracts](tracts.csv) contains all 206 census tracts in the three Indiana counties. The four estimate fields match the first file. Latitude and longitude are Census internal points in degrees. Five zero-household rows remain visible for audit. Chicago is a contextual comparison only.

## Reproduce offline

Place all three input files, [run.py](run.py) and [test_access.py](test_access.py) in the same directory. Use Python 3.9 or later. From that directory run the first command to generate the six tables below. If using the repository with saved results, run the tests first or write to a separate folder with `--output my-check` to avoid overwriting the reference.

```sh
python3 run.py
python3 -m unittest discover -v
```

The tests compare a fresh run with the CSVs in the results folder and check hand-calculated examples. If you generated those files yourself, compare at least two values to the independent checks in the learning guide. No network, additional packages or random draws are needed.

| Output | Meaning |
| --- | --- |
| [Area estimates](results/areas.csv) | Observed percentages, approximate margins in percentage points, 90% limits and size-standardized estimates |
| [Size calculations](results/strata.csv) | Sixteen strata with common weights and contributions to standardized percentages |
| [Hypothetical hubs](results/hubs.csv) | Three fictional destinations anchored to rounded, household-weighted county coordinates |
| [Hypothetical distances](results/routes.csv) | One populated tract per row, nearest hub, grid and modeled route kilometers |
| [Coverage scenarios](results/scenarios.csv) | Twelve mode, wait and threshold combinations. Eligible means the modeled duration is at or below the cutoff. |
| [Distance sensitivity](results/sensitivity.csv) | Nine 30-minute comparisons with three assumed distance multipliers |

The original [four-row percentage check](results.csv) remains for comparison with the introductory calculation. The extended model writes only to the results directory by default.

## Rebuild the source extract

Download the [national data file](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b08201.dat), [national geographic labels](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/Geos20245YR.txt) and [Indiana tract Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_tracts_18.txt) as original files outside the repository. Use [extract.py](extract.py) to confirm their SHA-256 digests and reconstruct all three CSVs. Replace the example paths with the paths to the saved files.

```sh
python3 extract.py /path/to/acsdt5y2024-b08201.dat /path/to/Geos20245YR.txt /path/to/2024_gaz_tracts_18.txt --output my-inputs
python3 run.py --input my-inputs --output my-check
```

The extract joins full geographic identifiers, including the tract prefix on the Census side. Review any change in source version or hash. [Summary file documentation](https://www.census.gov/programs-surveys/acs/data/summary-file.html) and [Gazetteer documentation](https://www.census.gov/geographies/reference-files/time-series/geo/gazetteer-files.2024.html) explain the two products.

**Evidence boundary.** This AI-assisted exercise uses public aggregate data and an unvalidated transport model. It cannot identify anyone's travel options, medical needs, use of care or missed appointments. Keep new contributions separate from this reference.
