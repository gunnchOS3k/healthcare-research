# GH-03 · What can sit on the same chart?

[Comparison chart](index.html) · [Design](design.md) · [Source register](sources.md) · [Lesson](learn.md) · [Worked answers](answers.md)

**Decision.** Use the narrower 2015 survey comparison to teach how the membership rule changes the display. Decline a country ranking. Keep the [original 2024 table](../../comparison/GH-03/inputs/indicators.csv) unchanged and its Canadian sending rate blank. Its US item, Canadian item and artificial test rows cannot supply a harmonized pair. The [original matching exercise](../crosswalk/README.md) remains applicable.

In a different, historical question the [primary report](https://www.commonwealthfund.org/sites/default/files/documents/___media_files_news_news_releases_2015_dec_osborn_ff_embargoed_1272015.pdf) asks about electronic clinical-summary exchange capability with doctors outside a practice. Among the four selected countries, the published Canadian estimate is 19%. Australia's 34% and New Zealand's 75% share the nominal specialty group. Recruitment differs. A broader specialty rule admits the US estimate of 42%. Requiring both the Canadian specialty group and the same recruitment category leaves zero comparisons. A mapping decision changes the set that can be discussed.

The Australian difference is 15 points. If both percentages were rounded to nearest, display precision permits a gap between 14 and 16. This calculation covers rounding only. Estimates are survey weighted. The item denominators, full weighting design and covariance for these comparisons were not recovered. Do not use the study totals to simulate confidence limits. These historical self-reports cannot establish contemporary performance or national superiority. Seek independently extracted item wording, frame details, standard errors and survey documentation before interpretation.

## Reproduce offline

Read [four input rows](historical.csv). The code compares exact codes, with country serving as the row identifier. Study sample size is metadata. Run `python3 -B report.py` in this directory to verify the [frozen inputs](inputs.sha256) and regenerate the [nine decisions](screens.csv) and chart in memory. Run `python3 -B -m unittest discover -v` for missing definitions, zero and invalid rates, specialty and recruitment restrictions, rounding and historical controls. The country order is fixed by the teaching question. No new information was entered into the old panel.
