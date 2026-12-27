# PH-01 · Where would you investigate transportation barriers?

**Access pilot · Public aggregate survey estimates.** A community team wants to understand access to appointments across Chicago and three Northwest Indiana counties. Vehicle availability is one planning input. A household without a vehicle may have excellent transit, and one with a vehicle may still struggle to reach care.

## Read the estimates

The [Census Bureau ACS 2020–2024 five-year table B08201](https://api.census.gov/data/2024/acs/acs5/groups/B08201.html) covers households. E001 is the total, E002 the count with no vehicle available. M001 and M002 are the corresponding margins of error at [90% confidence](https://www2.census.gov/programs-surveys/acs/methodology/design_and_methodology/2024/acs_design_methodology_report_2024.pdf). The four-row [extract](households.csv) keeps both margins. [Calculated shares](results.csv) are point estimates, 100 × E002 / E001. No margin on a count applies directly to its percentage.

| Geography | All households ± MOE | No vehicle ± MOE | Share |
|---|---:|---:|---:|
| Chicago city, IL | 1,160,205 ± 3,944 | 308,497 ± 5,194 | 26.59% |
| Lake County, IN | 195,130 ± 954 | 14,036 ± 1,079 | 7.19% |
| Porter County, IN | 68,639 ± 517 | 2,320 ± 466 | 3.38% |
| LaPorte County, IN | 43,633 ± 564 | 2,079 ± 383 | 4.76% |

**Decision memo.** Start by asking local partners about transit coverage and appointment times. Porter has a larger point estimate for the count than LaPorte but a smaller share. Sampling uncertainty makes a firm ranking especially precarious. The city and counties are different geographic units. This four-area selection cannot represent the whole region. No missed visits, travel times, household medical needs or actual facility locations are measured.

**Practice.** Rebuild the shares from counts. Compare the combined three-county figure with a simple mean of the three percentages. Which weights each household equally? Now imagine two fictional routes to a clinic. Driving takes 18 minutes on both routes. Transit takes 28 or 52. At a 30-minute threshold, then at 60, which opportunities are reachable by each mode? Keep these hypothetical times out of the Census table.

## Reproduction and D02 protocol

Run `python3 scripts/pilots.py` from the root to rebuild the shares offline. For an independent source check, download the [table file](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b08201.dat) and [geographic labels](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/Geos20245YR.txt) outside the repository using the [summary file guide](https://www.census.gov/programs-surveys/acs/data/summary-file.html). Run the following from this folder. The script checks the original file hashes and joins on full GEO_ID. An updated data release needs explicit review.

```sh
python3 extract.py /path/to/acsdt5y2024-b08201.dat /path/to/Geos20245YR.txt
```

**Proposed study, unreviewed.** For D02, compare the proportion of tract households within predefined travel-time bands to a specified service by car and scheduled transit. Verify public data licenses, facility services, hours, vintage, weekday and weekend schedules, and cross-state coverage first. Declare how unreachable routes, Census uncertainty and population weighting will be handled. Vary departure times and thresholds. Assess tract-level aggregation bias and consult communities before interpreting gaps. There is no map or estimate of travel access yet.
