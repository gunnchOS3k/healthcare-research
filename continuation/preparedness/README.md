# Preparedness teaching simulations
Private AI-assisted invented inputs. [Design](design.md) fixed before execution. Python 3.9+ standard library, fresh destination.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c outputs.sha256
```

* [CP-05](CP-05/learn.md). [Area allocations](results/CP-05-trace.csv) pair fictional grid coordinates with delivered and unmet kit counts. Costs and opening fees are arbitrary budget units. Ratio comparison is exact before six-place reporting.
* [OR-04](OR-04/learn.md). [Call ledger](results/OR-04-trace.csv) records arrival minute of each call in minute, vehicle arrival in arrive and dwell minutes in stop. N, C and S are synthetic zones. Means shown to four decimals.
* [OR-05](OR-05/learn.md). [Slot ledger](results/OR-05-trace.csv) uses absolute simulated hours, with duration and wait in elapsed hours. Left is transport departure, blank for local service. Repeated baselines match one travel setting each.

All scripts isolate chosen assumptions. G10 and G18 would need independent designs, representative inputs and human evaluation. No dispatch, transfer or clinical guidance.
