# CP-02 · Community benefit investment

Which outreach plan brings the most additional households without a vehicle within modeled reach per dollar committed? Compare that choice with maximizing the number reached or protecting the least-covered county.

**Evidence boundary** The household estimates and geography are public. All service points, prices, hours and travel assumptions are fictional. A household without a vehicle is one planning indicator. Neither unmet need nor clinical access is observed.

At a 30-minute daytime limit, B leads on efficiency at **763.75 additional no-vehicle households per $10,000**. With up to $90,000, A+C adds the most at 5,608. A+E yields the highest minimum county share. Start with the [decision memo](memo.md) and [working manuscript](G09.md).

## Reproduce the comparison

Use Python 3.9 or newer. Open a terminal in the CP-02 folder. These commands require no downloads or packages. The first creates a separate output folder and the second checks the reference files.

```sh
python3 -B run.py --output my-results
python3 -B -m unittest discover -v
```

Use [run.py](run.py) with no arguments to regenerate results in place. For a sensitivity run, put copies of both inputs in a folder named variation, edit a candidate price there and run `python3 -B run.py --input variation --output different-price`. The [tests](test_investment.py) include a hand distance check, overlap, hours, feasibility and byte reproduction.

## File guide

| File | Unit and purpose |
| --- | --- |
| [tracts.csv](tracts.csv) | 206 public tract records. Keep GEO_ID as text. E001 and E002 are household and no-vehicle counts. M001 and M002 are their 90% margins of error. |
| [partners.csv](partners.csv) | Three hypothetical existing and five candidate sites. One means open. Costs cover one pilot period. |
| [minutes.csv](results/minutes.csv) | 201 populated origins by eight sites, before applying hours. |
| [plans.csv](results/plans.csv) | 144 window, threshold and site combinations, including unfunded options. |
| [decisions.csv](results/decisions.csv) | 72 winners after applying budgets and objectives. |

## Provenance

The tract file reproduces the PH-01 public input byte for byte. SHA-256 is `6b4202a6c66ff0ffd29966069d200f4c13803041ec8a1f1dddfc471dff48c215`. From [ACS 2020–2024 B08201](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/data/5YRData/acsdt5y2024-b08201.dat) select tract IDs prefixed 1400000US followed by 18089, 18127 or 18091. Retain the first two estimate and margin pairs using the [table dictionary](https://api.census.gov/data/2024/acs/acs5/groups/B08201.html). Match the 11-digit tract suffix to the [2024 Indiana tract Gazetteer](https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_tracts_18.txt) for internal points. Use the full GEO_ID to match [Census geography labels](https://www2.census.gov/programs-surveys/acs/summary_file/2024/table-based-SF/documentation/Geos20245YR.txt) for display names. Sort by full ID before saving. The analysis uses counts and internal points, with no individual records.

## Learn and rebuild

Follow the [seven steps](learn.md) with a copy of [starter.py](starter.py). Then use only the [independent brief](challenge.md) and two inputs. Consult the [worked key](answers.md) after recording your own decision and assumptions.
