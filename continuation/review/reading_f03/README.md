# F03 • When a shared checklist loses the service distinction

[Practice](learn.md) · [Key](answers.md) · [Source and authority map](sources.md) · [Local design](design.md) · [Venue checks](routes.md)

**Decision for this evidence review.** Retain a common core and a service-specific branch. Ask the analyst to establish which page and action they coded before marking an extraction complete. If that cannot be established, hold it for source review. Do not turn this into a form for applicants or a ruling on any actual request.

The [GH-01 pilot](../../comparison/GH-01/memo.md) separated roles. The [crosswalk](../crosswalk/README.md) tested how much a broad comparison depended on indirect evidence. The [fee study](../fee_alignment/README.md) distinguished dates and action clocks. Here the new question is whether one fixed set of prompts can retain two public descriptions of the **same digital administrative action**.

## Matched scope on 1 January 2027

The action is asking to correct a disputed substantive fact in one's own previously authored outpatient visit note. The [VHA amendment section](https://department.va.gov/privacy/privacy-act-requests/) distinguishes secure-message handling from the copy route. The [City of Helsinki own-data section](https://www.hel.fi/en/health-and-social-services/data-and-the-rights-of-the-client/requesting-client-data) distinguishes its electronic rectification form from viewing or accessing information. Both cover more than outpatient care. This pairs the public instruction functions, without equating organizational levels, effective dates or local service availability.

**A, B and C** capture the correction destination, identity-related wording and disputed detail. The VHA page also describes a note title and date, D and E. The Helsinki passage asks how the detail should be corrected, F. The cards contain marks only. The labels assess whether an analyst preserved those cues. An omission from a passage establishes no exemption from other requirements.

## Exact comparison

Enumerate all 64 mark sets twice, once under each page. Six of these 128 tests have complete extracts by definition. This is deliberately an exhaustive stress grid. The relative frequencies do not describe analysts or service users.

| Checklist | Largest number of checks | Incomplete marked complete | Complete held |
|---|---:|---:|---:|
| Common core ABC | 3 | 10 | 0 |
| One card ABCF | 4 | 3 | 1 |
| One card ABCDE | 5 | 1 | 3 |
| Union ABCDEF | 6 | 0 | 4 |
| Correct branch | 5 | 0 | 0 |
| Both branches swapped | 5 | 4 | 4 |

Four mark sets have opposite verdicts under the two pages. No deterministic rule that ignores the service can avoid at least one error on each. The union attains this **four-error lower bound** with no unsupported pass. The branch is exact by construction. Its advantage presumes accurate service identification and ignores the cost of finding that identifier. Using the wrong branch in only one direction produces four errors on the affected 64-card grid.

**Worked proof.** Two supersets contain ABCDE, four contain ABCF and just one contains both. This leaves 2 + 4 − 2 × 1 = 4 disagreements. Requiring ABC passes eight mark sets under each service. Only six of the 16 passes are complete. If a reviewer accepts ABC after omitting D from a VHA card, the title cue is lost. For Helsinki, missing F loses the requested change. [All single omissions](results/omissions.csv)

## What the conclusion depends on

* **Meaning.** Typed-name wording and an electronic sign-in instruction are not equivalent identity controls. Keeping them separate gives ten conflicting patterns over 256 tests. Adding a VHA directive's separate reason cue with the original identity grouping gives eight over 256. Doing both gives 18 over 512. These are different cue universes. Do not rank them by raw counts.
* **Dates.** The displayed updates were 71 and 122 days old. A 120-day documentary cutoff admits only one, so paired results are withheld. At 122 both pass. Same retrieval day is supported. Identical update dates are absent and matched effective periods remain unverified. No observed correction, payer match or paired operational rate is available.
* **Denominators.** [Lam et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC7973482/) print 342/627 as 56% in the abstract. That is 54.5455%. The Results report 342 of 614 answers, or 55.7003%, with 13 missing. [Kujala et al., Table 2](https://www.jmir.org/2022/6/e37438/) report 65 of 2,178 coded mentions of a benefit, or 2.9844%. Contact, benefit mentions and completed corrections are separate endpoints. No cross-country rate was calculated.

## Rebuild and audit

Run from this folder with standard Python 3 and the private continuation tree in place.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
```

The tests compare [24 rules and settings](results/comparison.csv), keyed by `scope, identity, rule`, with an independent count of supersets, check every [checklist budget](results/budgets.csv), [mark pattern](results/profiles.csv), [date boundary](results/recency.csv) and [published fraction](results/denominators.csv), and regenerate all seven tables in a temporary folder. [Historical checks](results/controls.csv) cover the original actor rows and supporting crosswalk, reaggregation of earlier cancellation summaries and earlier edition tags. They do not revalidate actual events or legal applicability. [Check log](verification.txt) · [Local freeze timestamp](frozen.txt). Optional second copy in a working tree with `python3 -B run_f03.py replay` then `diff -r results replay`.

Human review still needs two independent language-aware extractions, source-version and applicability checks, matched authority, financing and audit evidence, and separate permission for any actual service study. No account, private record, submission or institutional action was used.
