# Coordination and evidence exercises
[Locked design](design.md). Fictional AI-assisted examples for administration. No people, actual device claims or eligibility determinations. Use Python 3.9+ from this directory and a fresh output name. Each ID includes a blank challenge, lesson, key and board memo.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

* [SP-03](SP-03/learn.md). Each case has two independent transitions. Due and primary delay use minutes after the task is sent. Backup delay starts at fallback. Empty times indicate no reply or no request. [Responsibility log](results/SP-03-trace.csv) records exactly one accepted role if available. G08 needs a separate workload and handoff study.
* [SP-05](SP-05/learn.md). Arrival and home bounds use minutes after 08:00. The return trip is a duration. Capacity is simultaneous places at each start. [Assignments](results/SP-05-trace.csv) show possible windows and one selected placement. G07 requires comparable cross-service allocations and actual costs.
* [EX-04](EX-04/learn.md). Gates identify documentary topics and required roles. Files have a release version, role, verification flag and first available stage. [Appraisal](results/EX-04-trace.csv) records supporting files and strict failure reasons even under the naive rule. G12 requires independent evaluation. No treatment or adoption assessment was conducted.
