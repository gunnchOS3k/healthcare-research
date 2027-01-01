# Health Informatics Research Laboratory • local exchange 1.0

Start with [HI-02](HI-02/learn.md), then [HI-05](HI-05/learn.md), [HI-01](HI-01/learn.md) and [HI-04](HI-04/learn.md). Open [protocol](protocol.md) for local profiles, fixed cases and decision boundaries. Use synthetic files only. No code transmits records.

## Rebuild from the informatics directory

Core checks require Python 3.9+ and Node (tested 24.9). The external test used CPython 3.12.14. To recreate its dependencies in a fresh copy, install requirements.txt into .deps with the same Python version. The local .deps folder is ignored and excluded from distribution. No package installation is required for the core checks.

```sh
python3 -B -m unittest -v
python3 -B run.py --out fresh-core
python3.12 -m pip install --target .deps -r requirements.txt
EXTERNAL=1 python3.12 -B -m unittest -v
python3.12 -B run.py --external --out fresh-full
diff -r results fresh-full
shasum -a 256 -c freeze.sha256 -c checks.sha256
```

Use fresh output names. Core mode leaves external fields marked unrun. The complete test regenerates all six outputs in a temporary folder and compares bytes. The Node receiver takes JSON on stdin. Inputs are fixed by freeze.sha256. HI-02 people are entirely invented. Active is a recorded Boolean, visit duration uses uninterrupted minutes, times carry offsets. HI-05 retains the original simulation. Speeds represent degrees per second. HI-01 links through visit identifiers to completed synthetic visits only. HI-04 values are scripted, with confirmed_language supplying the oracle. No randomness. The first exchange run passed. A subsequent implementation refinement replaced an explicit missing-ID demonstration with a real blank-field mutation and added independent identity, route and confirmation tests. Outputs stayed identical.

## Evidence

[Trial matrix](results/trials.csv) separates direct reconstruction (outcome and field), schema, parser and reconstruction after reserialization (after_parser and after_field). Expected means a predetermined test label. Match means exact equality of listed fields after clock normalization. Mismatch means decoded but different. Reject means local rule failure. Unavailable means no external parser output. The receiver covers named mutations only. The use of native date parsing does not ensure rejection of every impossible calendar date.

| Synthetic path | Cases | Schema rejects | Parser rejects | Local holds | Source differences |
|---|---:|---:|---:|---:|---:|
| Visits | 11 | 2 | 1 | 7 | 2 |
| Logger A | 20 | 1 | 0 | 15 | 2 |
| Logger B | 20 | 1 | 0 | 15 | 2 |

The schema catches missing offsets in all streams. The external parser accepts them. The local receiver rejects all three before time comparison. Across 50 parser-accepted fixtures, local outcomes after reserialization agree with direct outcomes. A structural parser does not promise enforcement of our site rules. The same programmer implemented the new writer and receiver. No proof of independent clinical interoperability, complete profile conformance or global error rates. The [field audit](results/audit.csv) reports booked shares and typed fields separately. G18 still needs capacity semantics and delayed availability testing. B02 needs independent human design review and a second implementation maintained outside this exercise.

## Technical sources checked 2026-12-27

- [HL7 R4 validation coverage](https://hl7.org/fhir/R4/validation.html) distinguishes structure from business rules. [HL7 downloads](https://hl7.org/fhir/R4/downloads.html) supplies the included [draft-06 schema archive](https://hl7.org/fhir/R4/fhir.schema.json.zip) under the [specification terms](https://hl7.org/fhir/R4/license.html).
- [Bundle bdl-7](https://hl7.org/fhir/R4/bundle.html) and [Observation obs-6](https://hl7.org/fhir/R4/observation.html) inform identity and absent-value checks. [Provenance](https://hl7.org/fhir/R4/provenance.html), [Patient](https://hl7.org/fhir/R4/patient.html) and [Encounter](https://hl7.org/fhir/R4/encounter.html) supply the resource models. Local constraints exceed base requirements.
- [fhir.resources 6.4.0](https://pypi.org/project/fhir.resources/6.4.0/) declares FHIR 4.0.1 in its installed module. The initially inspected 6.5.0 targets 4.3.0 and was replaced before freezing and testing.

AI-assisted design, coding, execution, instructional text and technical source checking by Codex on 2026-12-27. No manuscript text changed. Original AI history, contributions, compliance, external validation, private independent reproduction and scientific review unresolved.
