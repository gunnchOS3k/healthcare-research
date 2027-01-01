# Supply and lifecycle exercises

Run `python3 -Bm unittest discover -v` here for temporary builds, input verification and boundary checks, or `python3 -B run.py --output /path/to/new/folder` to export. Python 3.9+. Generate.py takes a new folder and creates order and bid histories. Fleet and packaging terms are hand-built inputs. Each blank kit contains challenge.md and CSV inputs only. See protocol.md for the frozen comparisons.

- SC-02 settings are delay days, shared disruption flag and B allocation per order. Due is quantity before disruption. Inventory includes still-pending deliveries. Within_budget refers to incremental spend. These scheduled orders differ from SC-01 reorder rules.
- SC-03 settings are annual discount percent, lost hour value, capital ceiling and replacement year. Zero means keep. Lifecycle rows reconcile beginning age and present value by year. Terms are per cart. The exercise does not incorporate evidence criteria or other costs required by G12.
- SC-04 settings are months included, exclude-unknown flag, minimum delivery score and relative delivery weight. Unknown is included within ordered. Winner codes 1, 2, 3 mean A, B, C. Zero means no eligible supplier. Scorecard rows retain all candidates. No shared supplier identities connect G01 to other studies.
- SC-05 settings are budget, halved supply flag and added demand per product. Costs and weights are per lot. A–E show selected lighter lot counts. Negative markers mean no complete feasible order. Combining the mass result with energy or transport in G11 would require consistent boundaries.
