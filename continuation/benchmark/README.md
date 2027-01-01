# HQ-01 · Which Indiana hospitals can be compared?

**Use the facility comparison to audit coverage. Withhold a performance ranking.** This public-data exercise extends the small simulated rehearsal. The two use different units and must remain separate. An independent [A02 reporting audit](STRESS.md) shares this folder’s test runner only.

## Rebuild and provenance

Run `python3 -B run.py --output /path/to/empty/folder` from continuation/benchmark and `python3 -Bm unittest -v` for temporary-file reproduction and failure checks. Standard Python 3.9+, tested on 3.14.7. Offline inputs are input.csv plus the [paired simulation tables](../operations/HA-01/) for the separate reporting audit. Optional `python3 -B run.py --fetch` downloads the pinned national CSV into memory and compares both its SHA-256 digest and filtered bytes before regenerating the local results. It stops if the release changes. Run `shasum -a 256 -c digests.txt` to verify the saved checkpoint.

On 27 December 2026 the [CMS public dataset](https://data.cms.gov/provider-data/dataset/632h-zaca) was retrieved from the distribution in [metadata.json](metadata.json), taken from [the CMS metadata endpoint](https://data.cms.gov/provider-data/api/1/metastore/schemas/dataset/items/632h-zaca). Release 12 November 2026, modified 20 October. Full national CSV SHA-256 is pinned in run.py. extract() retains just the ten fields needed for state, facility and measure selection, dates, score, bounds, volume and footnotes. No individual records, addresses or facility names. CMS public access is recorded. No separate distribution license is stated in this metadata. Confirm reuse conditions before publication.

Use the [CMS footnote crosswalk](https://data.cms.gov/provider-data/topics/hospitals/about-data), codes 1, 5 and 29, the [file dictionary](https://data.cms.gov/provider-data/sites/default/files/data_dictionaries/hospital/HOSPITAL_Data_Dictionary.pdf) and [CMS description of unplanned visits](https://data.cms.gov/provider-data/topics/hospitals/unplanned-hospital-visits). The comparison uses published heart failure 30-day readmission scores. Never multiply those scores by facility denominators to reconstruct cases.

## Seven-stage walkthrough

1. Explore two rows for the same facility. Hybrid_HWR spans July 2024 through June 2025. READM_30_HF begins a year earlier. Predict the consequences of pooling them.
2. Explain what an unavailable field means. Code 1 flags insufficient volume, 5 unavailable results with more than one possible reason, 29 an exception with partial coverage. Dates alone cannot resolve code 29.
3. Reproduce the scorecard. Each row in [results/HQ-01.csv](results/HQ-01.csv) counts included hospitals and mutually exclusive exclusions. The separate [decision log](results/exclusions.csv) records every disposition, including other measures.
4. Rebuild one setting. Import as text. Verify unique facility and measure pairs. Select READM_30_HF, the full window and no footnote. Require a positive numeric denominator and score between 0 and 100. Sort included scores as numbers. Average positions 42 and 43 for the 84-row median. If the count differs, check whether numeric scores with partial coverage entered.
5. Start a new attempt with [the independent assignment](challenge.md) and input.csv. Keep [the key](answers.md) separate.
6. Extend the missingness audit. Compare how often each rejection reason occurs at the two volume floors. Explain why switching the order of exclusions changes a reason count.
7. Defend a board decision. Why keep an unranked distribution? Which providers are least represented after filtering? What evidence would permit meaningful uncertainty comparisons?

**Briefing.** Using the strict setting retains 84 of 114 facilities. Median score is 21.0%, range 17.7–24.0%. Raising the denominator floor to 300 leaves 37 with the same median. The larger floor is an exploratory filter and can exclude facilities serving smaller populations. Including partial periods separately yields 90 facilities and a median of 20.95%. None of these sets provides both published bounds here. The distribution describes selected facilities. It cannot distinguish clinical quality, reveal individual risk or justify incentives. Before allocating review hours, estimate the cost of manual source reconciliation and assess the omitted facilities separately. No dollar estimate is supportable from this file.
