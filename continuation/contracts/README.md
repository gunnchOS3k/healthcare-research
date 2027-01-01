# Payment workflow, contract and conditional value exercises

Fictional educational models with separate populations and clocks. [Fixed comparisons](design.md) and [input fingerprints](freeze.sha256) preceded the analyses. AI-assisted design, implementation and teaching. No empirical, human or institutional validation. No financial or medical recommendations.

Run in this directory using Python 3.9+ standard library. Use a fresh folder. All nine outputs including both charts are byte-checked.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

* [VC-03](VC-03/learn.md). Requests identify case, channel and binary field presence. Repairs specify review order and days to readiness. [Check ledger](results/checks.csv) records one check per field and day including unsuccessful checks. Closed is binary. [Case totals](results/VC-03-trace.csv) collapse shared dates into rounds. [Scenarios](results/VC-03.csv) compare matched elapsed case-days. Sum time over requests even when they run simultaneously. No staff constraints or actual authorization decisions.
* [VC-04](VC-04/learn.md). Each loss is an annual excess in USD. Terms specify boundaries in USD. [Allocation](results/VC-04-trace.csv) divides each scenario and gives provider share of the next dollar as a percentage. [Descriptive summaries](results/VC-04.csv) and [allocation chart](results/loss.svg) compare tail burdens. G04 still requires a common encounter ledger linking timing, actual utilization and settlement terms across studies.
* [VC-05](VC-05/learn.md). Assumptions define USD outlay, calendar horizon, per-visit expense and maximum annual count. Binary profiles specify active years. [Sensitivity](results/VC-05-trace.csv) compares net amounts, expense coverage and capacity separately. [Thresholds](results/VC-05.csv) use −1 for no finite solution. [Chart](results/threshold.svg) shows modeled values through the capacity limit and joins sample points linearly. No real event reduction inferred.
