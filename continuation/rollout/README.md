# Three private rollout exercises

Fictional administrative records only. [Locked assumptions](design.md) with no random draws. AI-assisted data, coding, testing and guides. Human verification and observations remain open. No clinical service capacity, technical acceptance, investment decision or study authorization established.

Rebuild in this directory with Python 3.9+ standard library and a fresh output folder.

```sh
python3 -B run.py fresh
python3 -B -m unittest -v
diff -r results fresh
shasum -a 256 -c freeze.sha256 -c outputs.sha256
```

- [DH-03](DH-03/learn.md). Week numbers are days within a repeated seven-day cycle. Generated counts summaries. Other minutes reduce each staff member's daily time. [Daily trace](results/DH-03-trace.csv) uses −1 for an undefined age or wait. [Summary](results/DH-03.csv) uses −1 when subsequent days cannot be evaluated because recovery never occurred within 21 days. [Chart](results/queue.svg) shows the two-day outage, six minutes per report. F01 needs actual task timings and retention evidence.
- [DH-05](DH-05/learn.md). Feature IDs join requests to conditional change records. Required and passed are scripted counts, owner is a fictional role and check_day is relative to a hypothetical launch. [Matrix](results/DH-05-trace.csv) records binary defects and traceable status. The two batch flags enable patches independently.
- [RA-05](RA-05/learn.md). Gate and review_day identify fictional evidence records. Additions supersede earlier results only after their stated date. [Dossier](results/RA-05-trace.csv) records age and each reason for holding a gate. G12 would additionally need comparable real evidence, independent review and a definition of lifecycle costs across vendors.
