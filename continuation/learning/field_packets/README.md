# Private independent practice | seven field packets

Version 1.0 · 1 January 2027 UTC. These packets cover seven study directories and six project IDs. PH-02 has two separate questions. Give the learner just the relevant ZIP. Open START.md after extracting. Each archive contains a seven-stage lesson, a stand-alone study design, exact raw inputs and a versioned file manifest. The materials require no downloads, external service or access to the historical output tables. Stages progress from prediction and a hand calculation to a fresh reconstruction, failure tests and an oral defense.

| Archive | Private practice scope | Raw input provenance |
|---|---|---|
| [robust.zip](robust.zip) | PH-02, D01. Two regional frames, component bands, nested identities, capped and uncapped decisions and maximum regret. | 2020–2024 Census ACS B28001–3 tract extract and two earlier Northwest subsets for field reconciliation. [Original study design](../../review/access/robust/design.md) |
| [contact_limits.zip](contact_limits.zip) | PH-02, D01. Point cap scan, pooled capacity, varying common household totals and geographic floors. | The same tract extract. Reconstruct all intermediate bounds. [Base](../../review/access/contact_limits/design.md) · [Stress](../../review/access/contact_limits/stress-design.md) · [Counties](../../review/access/contact_limits/county-design.md) |
| [forecast_holdout.zip](forecast_holdout.zip) | AI-01, B05. Historical forecasts, paired synthetic paths, partial reports and fixed ticket budgets. | Fictional 175-day demand history. [Design](../../review/forecast_holdout/design.md) |
| [transport_bound.zip](transport_bound.zip) | PH-01, D02. Compare fixed timing windows and idle limits. Keep area summaries separate. | Historical four-row local timetable transcription and ACS B08201 area counts. [Design](../../review/transport_bound/design.md) |
| [benefit_overlap.zip](benefit_overlap.zip) | CP-02, G09. Original selections, shared catchments, capacity limits and partial site interruptions. | ACS B08201 tract counts and fictional sites, prices and operating windows. [Design](../../review/benefit_overlap/design.md) |
| [payment_timing.zip](payment_timing.zip) | VC-01, G04. Monthly controls, signed settlement, processing choices and daily balances. | Fictional administrative months. [Design](../../review/payment_timing/design.md) |
| [scheduling.zip](scheduling.zip) | HF-02, A05. Three-year payroll matching, expiry, discounting and conversion thresholds. | Fictional offer terms. [Design](../../review/scheduling/design.md) |

The seven archives contain eleven raw file instances from ten pinned source paths. The previous PH-02 device and cross extracts duplicate fields to test alignment. The same tract input appears in both PH-02 packets. The original archive case links do not imply seven independent empirical studies.

## Scope and use

The portable designs specify how to reconstruct the study decisions from data, including constants, control comparisons, units and tie rules. They deliberately leave the implementation to the learner. No precomputed bounds, historical scores, intermediate plans, worked keys, solution code, external links or software packages are in the archives. Input files preserve their exact bytes, with two unambiguous comparison names in robust.zip. Source acquisition, national-file reconstruction, original repository hash validation and later studies outside these directories are separate tasks.

Use privately. These materials grant no rights to redistribute source material or contact anyone. The timetable file contains retained historical times only. No timetable artwork or web page is included. Source provenance remains in the original folders. The Census geography and model choices establish no individual behavior, real access, route safety, participant consent or institutional approval. Fictional operating and payment comparisons supply no actual procurement or funding guidance.

## Instructor verification

The local [spot checks](spot.py) extract each packaged input set into a temporary directory, read only those raw files and independently compute selected quantities. The [tests](test_field_packets.py) compare those quantities with retained instructor records outside the packets. They also check naming, source equality, internal hashes, lesson structure, selected spoiler tokens, links, source code exclusions, safe paths and byte-for-byte regeneration. Examples include a small exhaustive nested table, all four geographic floors, both primary forecast methods across all seeds, fixed appointment endpoints, two competing site assignments, two daily ledgers and one calendar under two expiry rules. These are spot checks. No human completion, mastery or independent external reproducibility is attested. Codex assisted preparation and checking.

Use Python 3.10+ with the standard library here. Choose a new local directory name for any repeat. A source or design mismatch requires a reviewed new version. Original inputs, instructor tables and existing ZIPs stay intact.

```sh
shasum -a 256 -c sources.sha256
shasum -a 256 -c source_designs.sha256
shasum -a 256 -c archives.sha256
shasum -a 256 -c audit.sha256
python3 -B spot.py
python3 -B -m unittest discover -v
python3 -B build.py --new repeat
diff archives.sha256 repeat/archives.sha256
```

The [verification log](verification.txt) contains instructor-only comparisons. Keep it and all surrounding tools outside the independent packets.
