# Comparing responsibilities, payments and indicators

Private working studies • 1 January 2027 UTC • GH-01, GH-02 and GH-03. These exercises have different units. Neither the claim amounts nor the demonstration percentages describe the services in the first comparison. The [evidence and venue review](evidence.md) records every provisional source and publication hold for F03.

[Portal chronology and full-text follow-up](reading.md) · [Practice inputs](Practice.zip) · [Lesson](learn.md) · [Worked key](answers.md) · [Design](design.md) · [Indicator chart and payment ranges](comparison.svg) · [Earlier controls](../../comparison/README.md)

## 97 · Match only an action supported in both descriptions

The [dated source map](evidence.md) and [evidence inventory](scope.csv) distinguish an offered route from a requirement or institutional description. Source codes link to exact pages and limitations in the map.

| Function | US VA service | Helsinki health station | Interpretation |
|---|---|---|---|
| Cancellation route | My HealtheVet for eligible appointments, V1 and V2 | Maisa where enabled, H1 | Conditional route in both descriptions |
| Fallback | VA facility, V1 | Health station by telephone, H1 | Alternative channel described in each |
| Organizer | VHA outpatient scheduling directive, V3 | City responsibility for health care, H2 | Different organizational levels |
| Performance oversight | Facility director scheduling audit duty, V3 | Division committee decision role, H3 | Local transaction review still unknown |
| Funding | Medical Services budget proposal, V4 | Division-level central funding and fees, H4 | Actual transaction costs and payer remain unknown |

Recommendation for the comparison team. Restrict discussion to the route and fallback. Broad coding appears to support five pairs, three by accepting weaker context. Withholding H1 removes both directly comparable pairs. The next measurement is a second, independently coded source covering the actual workflow and reference period for each side. Do not apply the earlier fictional Medicare assumptions to VA or infer national performance. See [all 33 settings](results/GH-01.csv) and [165 field decisions](results/support.csv).

## 98 · State exactly when the ceiling resets

Both synthetic contracts pay five allowances totaling 500 against 605 in costs. Each pays 100% of positive excess up to 30 per settlement in the worked example.

```text
Single visit settlement   Payer 500 + 60 ──► Provider ──► Cost 605   Remaining cost 45
Whole book settlement     Payer 500 + 30 ──► Provider ──► Cost 605   Remaining cost 75
Pairs plus final visit    Payer 500 + 30 to 60                     Remaining cost 45 to 75
```

[45 contract comparisons](results/GH-02.csv) · [5,400 order calculations](results/settlements.csv). Requiring fixed settlement boundaries and documenting how unused capacity and negative amounts carry forward would make the comparison auditable. The two endpoints have no order dependence. Pair settlement produces four distinct payment amounts. Without actual contract and timing evidence, the amounts are only illustrative.

## 99 · Preserve the comparison boundary even if it appears redundant

The [crosswalk](results/indicators.csv) reports each missing value and definition gap. [80 screens](results/GH-03.csv) include incomplete metadata. Year alone admits three cases. Only one artificial comparison passes every definition, which leaves no real pair of countries to rank. Year, action and frame reproduce the same result on the original fixtures. A new row differing only in boundary defeats that shortcut. Record sampling and version metadata before considering any additional external comparison. The teaching indicators have not been refreshed as current estimates.

## Reproduce

Use Python 3 and its standard library in this directory. The [earlier 46 settings](results/controls.csv) match both the comparison exports and studio copies. [Seven checks](checks.txt) include a separate lookup for all document omissions, a running-account calculation of every settlement, denominator and boundary probes, archive inspection and complete output regeneration.

```sh
shasum -a 256 -c frozen.sha256
python3 -B run.py fresh
diff -r results fresh
python3 -B resources.py starter.zip chart.svg
cmp starter.zip Practice.zip
cmp chart.svg comparison.svg
python3 -B -m unittest -v
```
