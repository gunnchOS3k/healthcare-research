# Continuity drills

Run `python3 -B run.py --output replay && python3 -B -m unittest discover -v` here using Python 3.9+. Use protocol.md and freeze.txt to check the local pre-run design. Results are deterministic illustrations.

- HC-04. Each profile column counts new messages in the listed outage hour. Both delay fields report means per message in hours. Timely includes primary delivery with backup enabled. Extra and net compare against primary alone. Worthwhile is one for positive incremental value. Neither prices nor availability describe actual services.
- HC-05. Availability is measured from the start of collection. Sizes are bytes. Mean delay covers retained items from availability through completion. All summaries are assumed sufficient for aggregates only. [Transfer plot](results/drain.svg) omits waiting before restoration. Results assume perfect encoding and exclude energy limits.
- HG-03. Paper tickets identify one slot, starting revision and desired change each. Compare against one unit column of restored.csv. Applied denotes hypothetical eligibility only. Stale applied counts eligible slots with revision mismatch. Review ledger records slot-level reasons and fictional owners. This drill ends before resolving or updating anything. It cannot establish continuity readiness.

All inputs are invented. Authorized review would need actual task requirements, record controls and independently observed restoration conditions. Do not infer clinical benefit or a purchase decision.
