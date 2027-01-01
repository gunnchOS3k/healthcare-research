# Standalone reconstruction kits · Nine administrative exercises

Use the new archive for the relevant project, extract it into a fresh private folder and open **START_HERE.md**. Each copy contains a seven-stage lesson, source tables, pilot rules and a clarified extension design. The original packages remain unchanged. No network, completed output, answer key, scoring code or access to the surrounding study tree is required to attempt the exercises.

| Download | Projects | What was clarified |
|---|---|---|
| [Population capacity](population_capacity.zip) | SP-01, SP-02, SP-04 | North row, initial releases, two shifts per day for 84 days, paired absences and optional input seeds |
| [Office limits](office_limits.zip) | RA-01, RA-03, RA-04 | Queue timing, original weekly controls and the five dated document snapshots |
| [Arrival audit](arrival_audit.zip) | HI-01, AI-02, AI-03 | Historical cutoff and variants, calibration windows, shared bootstrap draws with seed 12003 and separate optional input seeds |

The three original lessons and ten input tables are unchanged inside the copies. Each learner copy of the design carries a note identifying its clarification. The pilot files preserve the applicable population, research-office and forecast protocols. The HI-01 section restates the linkage rules separately so that unrelated informatics examples and anticipated results remain outside the archive. The dated pilot instructions describe historical comparisons. Use the timing details in START_HERE.md to resolve ambiguities. The source records remain fictional. AI-02 deliberately includes later labels to test information timing. Keep them separate from the eligible predictors as directed.

## Local verification

For maintainers, use standard Python 3.9+ from this directory in the private continuation tree. The archives themselves stand alone.

```
shasum -a 256 -c sources.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B build.py fresh-copies
```

Use a fresh destination. [Generator](build.py) · [Checks](test_kits.py) · [Recorded run](checks.txt) · [Source fingerprints](sources.sha256) · [Deliverable fingerprints](proof.sha256). The checks inspect ZIP contents and internal links, match source tables, reconstruct the generated inputs from the stated seeds, confirm selected boundary conventions and compare rebuilt archive bytes. They do not establish independent human completion, domain validity or a new study result.
