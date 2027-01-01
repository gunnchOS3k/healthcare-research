# CP-02 · Community investment scorecard

[Open the standalone scorecard](index.html) · [Seven-stage lesson](learn.md) · [Worked check](answers.md) · [Design](design.md)

The HTML file works offline on its own. Open it with JavaScript enabled. Choose two site combinations under common hours, cutoff and budget. The first comparison corrects double counting inside each portfolio. The second separates shared geographic reach from the unknown overlap of participants. County comparison changes both portfolios. Evening example tests closures. Reset example restores the original teaching pair. Both presets also restore the common budget, cutoff and assumed rate. No choices are written to storage.

**Worked result.** At 30 daytime minutes and a $90,000 cap, B+C and A+C each fit. Their pooled commitment is $130,000. Their unique increments are 4,664 and 5,608 no-vehicle households. The two modeled catchments share 2,070 such households after excluding the current network. Even if both alternatives engaged half their potential households, the count unique to the second could range from 734 to 2,804. That conditional range reflects unknown membership. It excludes sampling uncertainty.

**Scope.** Private educational comparison of original CP-02 inputs only. [Source and rights record](../../../projects/CP-02/README.md) and [source review](../ledger_sources/access/README.md). Each current county share includes modeled baseline and additional reach. Site overlap can exceed the reach of a shared site because distinct sites can cover the same tracts. The combined plan is calculated as the union of paid sites in one fictional period. No budget or completion is promised. There are no patient-level data, real offers, provider relationships, eligibility rulings, allocation recommendations or tracked participants. Costs, locations, times, staffing assumptions and participation fractions are illustrative. The historical model assumes no capacity limit. Verify human usability, operating rules and permissions independently before any broader use.

## Reproduction

Keep this directory inside the private tree for regeneration. The builder verifies input hashes and embeds a compact version of all 144 historical plans, plus the calculation and interface scripts, in one page. It refuses to replace an existing file. Use a new local stem for each rebuild.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B build.py repeat
cmp index.html repeat.html
python3 -B -m unittest discover -v
```

The standard Python library suffices for the build. The full numeric suite also requires Node for two embedded JavaScript checks. They report skipped if Node is unavailable. [Verification log](verification.txt) records the actual run. Independent checks reconstruct candidate memberships from squared distances on decimal coordinates and original counts, replay all 72 original decision rows, and test every ordered portfolio pair against tract intersections. The 3,840 pairs include self-comparisons and both orders, each evaluated at 21 rates and three budget settings. Tiny enumerated sets check attainability of the mathematical endpoints. No common participation probability or person-level match is inferred.

For separate interface checks, [browser.cjs](browser.cjs) uses an existing Playwright installation and local Chrome. Run `node browser.cjs` in that environment. It exercises all plan layouts at 1366, 390 and 320 pixels, the disclosure control, paired arithmetic, invalidated choices, zero commitment and unexpected requests. This automated coverage cannot establish accessibility conformance or replace a person trying the page with assistive technology.

The coordinating agent reported a successful local Chrome run on 1 January 2027 UTC, covering all 144 layouts at each of the three widths without external requests or page errors. The [test notes](verification.txt) distinguish this report from the direct arithmetic test log.
