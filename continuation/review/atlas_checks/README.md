# Northwest Indiana connectivity atlas · PH-02

[Open the offline atlas](results/index.html) · [Decision lesson and oral defense](learn.md) · [Instructor check](answers.md) · [Design](design.md) · [Policy and authorship record](policies.md)

Use the standalone HTML file with local JavaScript enabled. The comparison selects ten tracts under one of five rules and two adjustable minimums. Use **Next list change** to move directly to the first threshold that changes membership. Try **500 households** and then **At least 1** place per county. Compare with the unfiltered ten. The tract selector and shortlists provide a text route to the same estimates as the map. Inspect a point, zoom in, or return to the entire region. No point is a household location. The map uses representative Census points on a local longitude and latitude grid. It provides no polygons, geocoded addresses or evidence of geographic contiguity.

## What changes first?

At 40 estimated households the original ten remain intact. At **41**, Lake 105 replaces LaPorte 426.02 and all ten choices fall in Lake. Requiring one place per county at the same threshold changes the distribution to eight Lake, one LaPorte and one Porter. A county minimum can protect representation while the small tract still drops out. The local lower-endpoint rule with no county minimum remains unchanged until **306**. These thresholds hold the original estimated denominators and regional benchmarks fixed.

A minimum of 500 excludes twelve populated tracts. **The removed tracts account for a larger share of each gap than of the household base.** The denominators below include the same three counties throughout.

| Population | Removed estimates | Regional estimates | Fraction excluded |
|---|---:|---:|---:|
| All households | 3,498 | 307,402 | 1.14% |
| Without a broadband subscription | 993 | 29,304 | 3.39% |
| Without a device | 669 | 16,438 | 4.07% |

Among the 189 remaining tracts, the unshifted comparison retains six of the original ten. A denominator threshold screens population size. It cannot establish survey accuracy or the fairness of excluding smaller areas. The two gaps may refer to some of the same households. Do not add their counts or interpret them as observed unmet need.

## How to check the thresholds

[All decision intervals](results/intervals.csv) contain 194 ranges × five rules × four county minimums. The controls are min_n, through, rule and minimum. Endpoints are inclusive. The final interval extends to all higher cutoffs. Each selection lists full IDs in rank order. Fields n, b and d mean total households, no broadband subscription and no device. Excluded counts refer to all tracts screened out before selection. Selected counts refer to the final ten. Infeasible rows have blank selection fields. Ranking results use full precision and ties resolve by ascending GEO_ID.

A threshold cannot change a feasible list while every incumbent remains eligible. The first larger threshold that changes the list is the smallest incumbent N plus one. This may also cause infeasibility. To test feasibility, compare the tenth largest N overall with the m-th largest N in each county for a minimum m greater than zero. The smallest of these four counts plus one is the first threshold that fails. With no county minimum only the regional count matters. Failure occurs at 2,530 for minima zero and one, 2,295 for two and 2,218 for three. At 2,218 the region still has 30 eligible tracts but only two in LaPorte.

## Earlier findings kept separate

- [Original PH-02](../../../projects/PH-02/README.md) provides the ACS 2020–2024 B28001 and B28002 counts, margins and 2024 Gazetteer reference points. Only its tracts.csv supplies the atlas data. All 206 rows remain visible. The 201 positive denominators enter ranking. All nine score and rank combinations, 27 sensitivity lists and the [30 earlier benchmark scenarios](../../labs/PH-02/comparison.csv) were checked against the saved controls.
- [Three-table evidence](../access/README.md) uses the additional B28003 table to recover an estimated 13,269 with neither resource at the retained values. The two original margins alone give a range from zero to 16,071 when tract bounds are summed. The minimum of two relative rates is neither count. The later cross-tabulation is absent from the displayed atlas.
- [Earlier denominator stress](../access/contact_limits/sensitivity.md) fixes lists and allows household totals to change within its constructed stress set. The atlas does the opposite operation for this diagnostic. It fixes estimates and changes eligibility and selection. At the earlier 100-unit limit, the northwest count list minus share list ranged from −117.29 to −13.41 expected units under variable totals. The Marion reversal belongs to a separate geographic frame.
- [Earlier county analysis](../access/contact_limits/county.md) uses a different capped expectation. Under one place per county versus none the earlier variable-denominator difference ran from −17.03 to +2.35 expected units. It cannot be used to value a change in the two-gap ranking. [Control checks](results/checks.csv) recompute the fixed-list contrasts using saved tract endpoint witnesses and compare all four earlier minimums. That check does not regenerate the original feasible endpoint sets or certify survey covariance.

## Reproduction

Use a fresh local output name from this folder. Python uses only the standard library. Node is needed for the embedded JavaScript parity check. The optional browser check uses an existing Playwright and Chrome installation.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B atlas.py repeat
diff -r results repeat
python3 -B -m unittest discover -v
node browser.cjs
```

[Tests](test_atlas_checks.py) compare the original point ordering with exact fractions. A second allocation method enumerates the 66 integer county splits before applying minimums and compares all settings with the stored choices. Browser arithmetic is compared separately at every interval start. [Test record](verification.txt). Further work requires human survey review, validation with users including assistive technology users, and a justified decision objective. Nothing here demonstrates actual connectivity quality, adoption, contact, treatment, geographic access, community endorsement or submission readiness.
