# Applied guides · private instructor index

Version 1.0 · 1 January 2027 UTC. Eight independent offline packets accompany the earlier supplemental raw archives. The original archives remain in their review folders. Each companion includes the original CSVs byte for byte under `inputs/`, an entry page, fresh study rules and a seven-stage lesson for every exercise. An internal file manifest identifies the exact version. The eight companion archives contain 32 CSVs and 19 exercises spanning 20 projects. HF-05 and RA-03 form one shared exercise. The PH-01 household check is a separate comparison within the travel lesson.

**Give the learner only the chosen ZIP.** Ask them to extract it locally and start with START.md. The guides permit paper, a blank workbook or a local program. Larger enumerations benefit from a local program. The teaching path moves from prediction and input checks through hand work, controls, independent reconstruction, challenge cases and an oral defense. The retained exercise data include separate fictional practice and assessment records for HE-01. Keep assessment attempts separate. No completion, competence or human replication has been recorded.

| Companion | Source ZIP under the matching review folder in results | Exercises | Files of data | Independent comparison |
| --- | --- | --- | ---: | --- |
| access_outreach.zip | inputs.zip | PH-04, CP-03, HE-05 | 3 | Linked needs, backup slots, task priority |
| navigation_checks.zip | practice.zip | PH-05, PE-03, PE-05 | 3 | Repair order, support runs, explicit reselection |
| care_coordination.zip | practice.zip | SP-03, SP-05, EX-04 | 5 | Desk contention, delayed arrivals, evidence losses |
| policy_endpoints.zip | practice.zip | GH-04, HP-01, HP-04 | 3 | Date windows, revised text, settlement periods |
| procurement.zip | inputs.zip | SC-02, SC-03, SC-04 | 5 | Mobilization, commissioning, bid weights |
| retention_training.zip | practice.zip | GH-05, HE-01 | 5 | Transfer limits, release for a shared session |
| travel_access.zip | practice.zip | PH-01 | 6 | Fixed and flexible timing, separate tract arithmetic |
| protected_service.zip | practice.zip | HF-05 with RA-03 | 2 | Protected research time with teaching held fixed |

## Content review

Each local rules sheet restates the necessary assumptions, controls, tie rules, failure conditions and tasks without importing the original research note. Prior outcomes embedded in source designs were removed, including the backup-request counts in the handoff project. Earlier URLs, answer keys, source programs, results, manuscripts and instructor records stay out of the archives. One project can use several passes over the same input. The original source checks and permissions still apply. No new redistribution permission is implied.

Use these examples only for private learning. The geographic comparison retains historical Michigan City Transit Triangle timepoints, planning windows and U.S. Census Bureau ACS 2020–2024 aggregate estimates. No path, usable route, arrival guarantee or linkage to individuals is established. The simplified geographic policy rules, payments, staff assignments, language support and other classroom comparisons do not give advice, eligibility or real operational decisions. This work makes no requests to external services.

## Reproducibility for the instructor

Run from this folder with Python 3.9 or later and the standard library. All checks run locally. The optional final two commands require an unused folder name. The builder refuses to replace existing files.

```sh
shasum -a 256 -c raw.sha256
shasum -a 256 -c protocols.sha256
shasum -a 256 -c archives.sha256
shasum -a 256 -c audit.sha256
python3 -B replay.py
python3 -B -m unittest discover -v
python3 -B build.py --new repeat
diff archives.sha256 repeat/archives.sha256
```

The original packet and design files are frozen in raw.sha256 and protocols.sha256. The builder uses the source directory names, a fixed allowlist, sorted members, stored bytes, fixed metadata and fresh private output directories. Tests compare new ZIPs byte for byte, check every raw input, examine each manifest and review the seven stages, file paths and known answer markers. The leakage scan checks known markers. A human reviewer should still look for unintended cues.

The instructor-only comparison.csv records 19 matched pairs from the earlier result tables. Rows are numbered with the header as one. replay.py extracts each ZIP to a temporary directory, computes the selected quantities from the enclosed raw inputs, then verifies the earlier table hashes and cell values. It checks a separate three-county tract upper bound too. Each comparison concerns one outcome in two settings. This sample does not recertify the full original grids. The protected-service check fixes service totals and carries forward the largest feasible research count. The travel check searches successive whole-minute thresholds while requiring full continuous coverage. Neither check imports the earlier study implementation.

Verification output and file hashes are saved in verification.txt and audit.sha256. Keep these, the regression tests, comparisons and scripts with the instructor. If a source drifts, review its rules and retained evidence before making a new version.
