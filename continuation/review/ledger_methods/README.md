# How the seven numerical rechecks work

Private, 1 January 2027 UTC. [Plan](design.md) · [Venue limits](routes.md) · [Sources and versions](inputs.csv) · [Text comparisons](checks.csv) · [Earlier table audit](prior.csv) · [Field totals](summary.csv)

All **211 selected table comparisons** and **196 additional figures, settings and counts in the prose** agree at the stated precision. This includes the same figures used in different contexts. We also checked 80,752 fields across the seven exercises. Counts include labels, component values and intermediate results. They describe verification work, not the number of scientific findings.

| Exercise | Recalculation | What the check cannot settle |
|---|---|---|
| HW-01 · A04 | Four rows in cohorts.csv reproduce the composition and missing-answer grids. Among 11,476 possible pairs of missing yes counts there are 300 negative gaps, 25 ties and 11,151 positive gaps. | A pair of counts carries no probability weight. No individual exhaustion and exit linkage exists. |
| HI-05 · B02 | Compare each reported minute with windows.csv on all four paths. The same 106.4 total over 11 reported, 12 scheduled or nine positive windows gives 9.67, 8.87 or 11.82 degrees per second. Check labels and counts in mutations.csv. | This stage rechecks recorded summaries and mutation labels. It does not validate an external receiver, the message specification or the raw signal. |
| HI-03 · B03 | Recount usability, alarm rates and releases from results/audit.csv across every rule, affected set and threshold. At nine slots the extra release is device D, minute 10. At ten the two seven-member sets agree by device and minute. | Alarm agreement still leaves label errors. The stored audit serves as the source, so potential upstream construction errors need separate checks. |
| AI-01 · B05 | Rebuild all 1,792 forecasts from demand.csv using only prior dates. Three matches give lower average absolute error than four comparable weekdays but more aggregate shortfall. | Tuning and primary comparisons share the same targets. The decision depends on the harm assigned to shortages and on forecast timing. |
| WR-01 · C01 | Each computation uses **traces.csv, masks.csv and rotations.csv together**. Rotate, exclude masked indices and preserve actual adjacency. Two 25% claims recompute as 24.9999999999% from the stored trace. The residual is retained. | Tests on constructed vectors do not establish performance on a worn device. Historical coefficient interpretation remains separate. |
| DH-01 · F01 | Replay windows.csv, a separate one-hour construction with 5,400 schedules, burst detail and summary rows. Distinguish a 3,150-second workload from a 150-second maximum. | Queue assumptions and work costs are synthetic. Shift offsets share one design. |
| HQ-05 · QI01 | Use weeks.csv and audit.csv. The first prompt reaches 114/120. Follow-up reaches 116/120 before audit and 113/120 after. Count three exclusions only once. | The 95% requirement on line 11 is a threshold. The first 95% on line 13 is the prompt outcome. QI01 cannot validate G20 as a whole. |

## Inspect a check

Select the draft, line and one-based character position in [checks.csv](checks.csv). The source column gives the primary file under the project. See [inputs.csv](inputs.csv) for the remaining dependencies and their fingerprints. The table register uses the original one-based CSV line numbers, including the header. For the narrative check, measured decimal values and percentages use half the last displayed unit. Counts and indexes require exact equality, with an additional 1e-10 allowance for floating point. The earlier table checks retain their own tolerances. Each text anchor must consume a whole signed number and cannot be reused within the same exercise. A check can cover only part of a line.

Run `python3 -B run.py` and `python3 -B -m unittest` from this folder. The first command checks the saved records byte for byte. The second includes grouped-number, duplicate-anchor and missing-value controls. No earlier draft, study, register or approval was changed.
