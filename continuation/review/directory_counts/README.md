# D03 · Which directory counts survive the disagreement?

**Keep the aggregate and withhold the profile ranking.** In New York's historical simulated-call report the 11 plans selected for a positive new-patient flag contribute 51 offers in 356 calls, with 29 in person. Those counts survive the alternatives tested below. The direction of the adult-profile versus child-profile offer-rate gap can reverse with a change to how just two plan-city blocks are split. No underlying call or tool records were recovered.

[Source locations, rights and supplement search](sources.md) · [D03 publication holds](routes.md) · [Earlier audit](../reading_d03/README.md) · [Practice](learn.md) · [Worked solution](answers.md)

## What the figures resolve

The [New York report, p. 25](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=25) gives **two** in-person offers in Table 6 for Rochester and **three** in Figure 6. The chart has no virtual-only offers. [Table 14 and Figure 14](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=36) support the three-offer reading, with 33 in person overall and 23 virtual only. The plan comparison on [p. 37](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=37) is consistent. These displays share one source. They cannot resolve 9 versus 8 network confirmations or allocate calls to profiles.

[Table 5](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=24) and Table 6 share both profile count rows and a 23% plus 67% inconsistency. Figure 5 shows two in person plus one virtual only, unlike Figure 6. The shared numbers warrant checking the underlying table preparation. They do not identify an error mechanism.

## What one disputed block could explain

Call each plan and city pair a block. Combine two profile rows for its total. The printed details and Table 14 agree on every city total except Rochester, which has only one plan. **For this calculation only**, require Table 14's city and profile totals and leave all other blocks intact. Subtraction then leaves one possible set of Rochester margins.

|Rochester profile|Basis|Calls|Network|Any offer|In person|
|---|---|---:|---:|---:|---:|
|A, adult|Printed detail|13|5|3|2|
|A, adult|Necessary residual|7|2|1|1|
|B, child|Printed detail|7|4|0|0|
|B, child|Necessary residual|13|6|2|2|

[Swapping the A and B labels](results/rochester.csv) restores the required call split but fails on the outcomes. The methods' two-thirds versus one-third description would give 264 versus 132 calls if literal. Neither 246 versus 150 in the detailed tables nor 240 versus 156 in the summary matches it. Do not force this description into either ledger.

### What if one other profile split changes?

Exclude Rochester and Table 9, the two plans lacking the listing-flag selection criterion on [p. 18](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=18). Freeze each non-Rochester block total, all four cities, both Table 14 profile margins and the positive presence of both profiles per block. Vary the profile split within the stated limits. The difference below is the percentage of retained A calls with any offer minus the corresponding B percentage.

|Permitted changes|Lowest difference in percentage points|Highest difference in percentage points|Distinct differences|
|---|---:|---:|---:|
|Rochester only|+2.134|+2.134|1|
|Rochester and at most one other block|−0.987|+4.932|70|
|Any block|−4.589|+6.477|210|

The same extremes hold with separate network and offer margins and with offers constrained to fit inside confirmations. In-person offers always fit inside any offers. The more restrictive reading reduces the number of admissible pairs of omitted splits in the free case from 146,288 to 62,620. Counts of possible margins carry no likelihoods. The ranges describe discrete possibilities, without implying that every intermediate value occurs. They depend on the chosen summary and block totals. The aggregate is fixed by those constraints, not independently confirmed.

**How to verify the endpoints.** Under the two-block limit, changing only the two excluded blocks cannot alter the retained profiles. Otherwise Table 9 stays fixed. Relax Rochester to every feasible call and offer split ignoring network and in-person constraints. For the free case relax both omissions this way. These relaxed problems give outer bounds. The [complete example margins](results/examples.csv) meet every endpoint with all constraints restored. Thus the extrema are sharp under the stated assumptions. Each example contains 36 aggregate rows, never simulated or inferred individuals. See [exact fractions and denominators](results/new_york.csv).

## Distinguish denominator changes from rounding

[Six targeted percentage pairs](results/selected_rates.csv) use nearest whole percent with half ties up. Compute success first, then its complement. Also round each share separately for comparison.

- Tables 5 and 6, profile A, report 23% and 67%. Table 13, Albany total, reports 45% and 65%. Pairs summing to 90 or 110 cannot share a complementary denominator under ordinary rounding. Three offers of 13 yield 23% and 77%. Nine of 20 yield 45% and 55%.
- Table 7, New York City total, gives 16% and 84% for 3 offers of 20. Exactly one smaller denominator, 19, fits the displayed pair without changing the numerator. No exclusion is documented here.
- Table 10 B and Table 11 total illustrate exact half percentages. Computing a complement after rounding success reproduces both pairs. Independently rounding both sides up at ties adds one point. A tie convention can matter without any conflicting count.

## Australian tool inventory

The [JMIR publication](https://publichealth.jmir.org/2024/1/e60079) reports 102 tools and 101 directories. Its Data Availability statement limits access to the study datasets to requests. No public dated item inventory or correction was located in the checked sources. The [university project page](https://www.canberra.edu.au/research/centres/hri/research-projects/mchart/media-policy-publications) points to a directory. It did not provide a verifiable historical extraction here.

|Count held fixed|Displayed percentage|Bases satisfying nearest whole percent, up to 102|Implication|
|---|---:|---|---|
|43 with wait or new-client details|44%|97 or 98|Three or four fewer than the stated 101. No such exclusions verified.|
|40 if the three described groups exhaust the category|44%|90 or 91|This interpretation also conflicts with the stated 43.|
|45 composite tools|About 44%|102|45/101 rounds to 45% or truncates to 44%. “About” permits imprecision.|
|30 silent on updates|30%|99, 100 or 101|30/102 rounds to 29%, while the counts 30 and 72 add to 102.|

A single fixed denominator cannot make all these displays exact. With a numerator of 43, truncation at 101 gives 42%, and switching to 102 gives 42% under nearest rounding. The [denominator search](results/australia.csv) includes floor alternatives, the compatible numerator at each stated base, 13/77 as a positive control and 19/101 versus 19/31 as two different language-field questions. The last two columns are mechanical substitutions. They do not authorize a new denominator.

The five update counts total 73 against 72 reporting tools. An exclusive partition fails. If every tool appears in at least one year band and each tool enters each band at most once, exactly one tool must occur in two bands. There are ten possible band pairs. If coverage is incomplete, the [attainable number covered](results/year_bands.csv) ranges from 42 to 72. For each missing tool one further membership beyond the first per covered tool is required. Multiple dates are a hypothesis. The counts cannot identify a year, a tool, an omitted code or a preferred correction.

## Reproduction and holds

Use Python 3.10 or newer in this folder and a new destination. [Design](design.md) and [timestamp](frozen.txt) precede execution. The first input check stopped because the design misstated the row count. The [documented correction](correction.md) records 18 blocks and 36 rows before the first successful run. The original files are unchanged.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B run.py fresh
diff -r results fresh
shasum -a 256 -c proof.sha256
```

[Runner](run.py) · [Independent arithmetic tests](test_counts.py) · [Dated verification](checks.txt). The tests check all witness margins and relaxed bounds, count admissible omitted splits independently for the free case, test integer display intervals with decimal rounding and verify coverage by set-union recursion. The two calculations share a source and are not human confirmation.

For PH-03, preserve dated field coding and an independent assessment of operational availability as separate work. A historical simulated offer can include conditional intake. None of these records establishes a local opening, referral completion, treatment, effect on access or current conditions. Human review of transcription, notices, source rights, definitions and actual evidence is outstanding. No requests, submissions or changes to earlier work.
