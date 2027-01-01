# Standalone service exercises

Private version 1.0, 1 January 2027 UTC. Choose a ZIP, extract it and open START.md. Work through one project's seven stages at a time. Each lesson includes the pilot rules needed before the more detailed experiment in design.md. Keep your first prediction, hand calculation, independent reconstruction, boundary test and one-minute defense together. Complete your attempt before consulting the separate parent study.

| Download | Project IDs | Main decision | CSVs | Input rows |
|---|---|---|---:|---:|
| [Community weights](community_weights.zip) | CP-01 | Which weights change a tract shortlist? | 2 | 412 |
| [Continuity](continuity_checks.zip) | HW-03, HQ-04 | When does deferral release cash, and when can a reviewer confirm a handoff? | 3 | 32 |
| [Service commitments](service_commitment.zip) | HS-02, DH-02 | What survives a closure or a fallback limit? | 3 | 1,477 |
| [Directory and referral](directory_referral.zip) | PH-03, CP-04 | How much verification or dispatch time fits? | 4 | 29 |
| [Arrival and service](arrival_service.zip) | HA-02, HA-05 | What can fit a shift or be inferred from one reported total? | 2 | 24 |
| [Resource planning](resource_planning.zip) | OR-02, OR-03 | Which clock starts the wait, and does a reply clear before cutoff? | 2 | 7,200 |
| [Event order](event_order.zip) | PE-02, HI-04 | How do ties or undated deliveries affect the result? | 2 | 3,604 |
| [Quality denominators](quality_denominators.zip) | HQ-01, HQ-02, HQ-03 | Who is included, assigned or still unresolved? | 4 | 245 |
| [Voice and response](voice_response.zip) | PE-01, PE-04, HS-05 | Where could scarce review time change an administrative outcome? | 5 | 44 |
| [Payment windows](payment_windows.zip) | HF-03, HF-04, VC-02 | How do deadlines, appropriations and revisions alter the ledger? | 3 | 384 |
| [Contract cases](contract_cases.zip) | VC-03, VC-04, VC-05 | How do checking slots, risk limits and receipt dates change thresholds? | 6 | 41 |

## Contents and limits

The 11 ZIPs cover 25 projects with 175 individual stages and 13,492 input rows. Each contains START.md, lesson.md, design.md, files.sha256 and its data. No outside lookup, random draw or reference code is needed. The [source manifest](sources.sha256) records the 11 parent freezes, 11 parent designs, 36 source tables and the earlier contract kit. The original [contract practice archive](../../review/contract_cases/Practice.zip) stays intact. Its six CSV files match exactly. This new version adds explicit pilot shares, conversion rates, discount rates and the definition of a cap hit.

- 35 CSV files are byte-identical to the frozen sources. PH-03's five historical public page records retain every field except the URL. Earlier coding notes are input judgments. No page was revisited or recoded. CP-01 and HQ-01 retain cached public aggregates. All other projects use fictional records.
- The archives deliberately retain necessary evaluation labels, including attendance, scripted confirmations, denials, recovered counts and episode windows. Those are inputs for scoring. Close the relevant fields while making the decisions identified in the lesson. HS-05 windows are packaged separately under evaluate_later. A self-study ZIP cannot enforce concealment.
- The portable design selects the methodological sections, omits references to unavailable parent verification files, and removes derived hints. Fixed trial counts, thresholds and tie rules define scope. No worked outcome, answer key, fitted decision, external address, solution program or source result table is provided. Keep the private tests and repository checks outside any learner handoff.

## Private verification

The [test log](checks.txt) records 14 passing checks. Tests independently compare each extracted fixture against the source by project, inspect member types, names, dates, checksums, comments and external references, verify seven stages per ID and regenerate all ZIPs byte for byte. The numerical checks recompute at least one quantity per project from unpacked files before comparison with prior tables. Examples include the point shortlist, processing clocks, annual margin, median under screening, first response misses, age-limited filings and insurer cap equality. These are targeted reconstruction checks. No claim of a complete second implementation, empirical validation or human mastery.

Run from this folder with Python 3.14.7 and the standard library. The final two commands use a new directory, preserving the distributed files. Choose another unused name on later runs.

```sh
shasum -a 256 -c sources.sha256
shasum -a 256 -c archives.sha256
shasum -a 256 -c proof.sha256
python3 -B -m unittest discover -v
python3 -B build.py fresh
(cd fresh && shasum -a 256 -c ../archives.sha256)
```
