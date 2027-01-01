# Energy and resource pilots
Private AI-assisted fictional cases. [Design](design.md) fixed before running. Use Python 3.9+ from this folder with a new destination.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c outputs.sha256
```

* [EX-02](EX-02/learn.md). [Hourly schedule](results/EX-02-trace.csv) uses ID sums for powered jobs. Points are invented preferences. Regular and heat represent ceiling paths in kW. No clinical loads, losses or start penalties.
* [EX-05](EX-05/learn.md). [Flow ledger](results/EX-05-trace.csv) uses kits throughout. Lowercase site letters denote hourly requests and limits denote receipt capacity. Both allocation rules are local heuristics.
* [FS-03](FS-03/learn.md). [Daily dashboard](results/FS-03-trace.csv) uses minutes after 09:00 and tray counts. Group labels reset daily. Blank cancellation means retained. No nutrition or staffing inference.
* [FS-04](FS-04/learn.md). [Subset inventory](results/FS-04-trace.csv) includes rejected combinations. Masks sum included IDs. Garage and entry divisors change annual lamp hours. Fictional capital dollars and gross cents are separate units.

F04, G10 and G11 would require distinct analysis plans, representative inputs and qualified review. No pooled estimates across these scenarios.
