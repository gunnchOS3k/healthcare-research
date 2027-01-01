# Procurement decisions · Projects 103–105

Private teaching materials, 1 January 2027. The three exercises extend the [supply pilots](../../supplies/README.md) with independent fictional inputs. Prices, constraints and delivery assumptions are illustrative. No medicines, actual contracts or institutional records are involved.

[Practice inputs only](results/inputs.zip) · [Seven-stage lessons](learn.md) · [Worked answers](answers.md) · [Frozen design](design.md)

## SC-02 · Can the second supplier arrive soon enough?

[192 comparisons](results/SC-02.csv) · [2,304 order commitments](results/budget.csv)

Choose delay days, shared disruption (0 or 1), plan and B units. Standing orders split every week. Options switch units only on flagged days with a mobilization time of zero, three or seven days. The model assumes the disruption is observable at dispatch. A B delivery date of zero means no consignment.

With A delayed seven days, independent B and 35 units switched per affected order, options cost $480 extra and leave $520 before the incremental allowance runs out. Three days of mobilization leave three shortage days and 14 lost units. Seven days leave six shortage days and 49 lost units, the same as all A. Immediate activation reduces shortage days to two with the same 14 lost units. A standing split costs $1,440 extra. The option assumes guaranteed capacity without an upfront fee. Actual cancellation rights, common dependencies, warning lead times, minimums and a verified cost of unmet requests remain open.

## SC-03 · How much of the replacement budget should the model use?

[54 comparisons](results/SC-03.csv) · [Replacement schedule by year](results/schedule.csv) · [Cart ledger](results/lifecycle.csv)

Choose annual and total capital limits, hourly value and commissioning hours per replacement. A through H show replacement years. Zero means keep. At $6,000 annually, $18,000 total and $60 per hour, increasing installation delays from 8 to 24 hours moves the least-cost plan from six replacements to four. Discounted cost rises from $36,596.92 to $41,130.43. Even under the larger delay that plan costs $6,989.68 less than keeping all carts in the model.

An unused capital allowance is distinct from a realized saving. Actual repair histories, installation overlap, backup coverage, resale, discount policy and the feasibility of staggered purchasing need independent review. The model has no minimum fleet availability constraint.

## SC-04 · What evidence would reverse the bid ranking?

[Interactive bid comparison and contract scorecard](outputs/SC-04-20270101/Bid-comparison.xlsx) · [108 comparisons](results/SC-04.csv) · [324 scorecard rows](results/scorecard.csv) · [Whole-record sensitivity](results/support.csv)

On a working copy change only the four amber cells in Bids. Set the window to 12 or 3 months, enter the delivery floor and set timely credit separately for A and B. Keep the fixed price order and monthly evidence unchanged. Cells are unprotected. Use rankings only when the input check reads Ready. Prices and weights remain fixed. Gaps remain visible after credit. In the CSVs percentages use the 0–100 scale. The workbook expects percentages such as 85%.

At the full-year 85% floor and zero timely credit, B leads under equal weighting and C leads with double delivery weight. Of 506 possible pairs of whole timely counts, double weighting gives C 330 leads and B 176. B needs at least 15 of its 22 unknowns credited as timely. This enumeration assigns no likelihood to a completion. The support file gives the first witness for each reachable outcome, with blanks otherwise. Verify how service opportunities, missed deliveries, incomplete evidence, ties and appeals would be defined before considering any real evaluation. No award is authorized.

## Reproduction

From this directory run the following with Python 3.10 or later. The new output path must be absent.

```sh
shasum -a 256 -c freeze.sha256
python3 -B run.py --output rebuilt
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
```

[Original control comparisons](results/controls.csv) cover all 3,642 prior summary and detail rows in the three studies. [Nine tests](checks.txt) include separate shipment events, a year-by-year subset solver, a three-cart enumeration, all missing-record count combinations, the saved workbook, the blind archive and byte regeneration of every file in results. Published decimal outputs use six places at most. Rankings use unrounded values.

The workbook works offline. Optional workbook rebuilding requires the local bundled spreadsheet runtime and its style utilities. Set SHEET_DEPS and SHEET_TOOLS to the dependency root and container_tools directory if relocated. Run `python3 -B workbook.py --output review-copy/Bid-comparison.xlsx` to regenerate the workbook and sheet previews. [Workbook checks](book-checks.txt) include all 108 rankings after reopening, out-of-range and missing controls, formula and formatting inspection. Desktop Excel display and physical printing were not tested. The workbook tests use content, since binary export metadata may vary.
