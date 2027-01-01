# B02 | Technical and editorial review

**Hold.** Private research notes, 27 December 2026. No manuscript prose, release, submission, contact or approval. The reviewer also implemented the supplementary pilot. The separate arithmetic path offers a cross-check. Human independence and clinical interoperability remain unverified.

## A semantic failure and a proposed correction

[HL7 R4 Quantity](https://hl7.org/fhir/R4/datatypes.html#Quantity) assigns meaning to comparator. A bound expressed as less than 14.2 differs from an exact 14.2. In eight fresh tests, the two original Python readers correctly rejected qualified quantities. The supplementary v1.0 Node receiver returned the scalar 14.2 for all four signs in both A and B, including after external reserialization. The external parser retained comparator presence. This is a local semantic failure outside the original challenge set. Preserve the adverse result separately.

**Use [receiver11.py](receiver11.py) for point-only rehearsal.** It returns a review hold for any comparator or primitive comparator extension in a collection. Remaining requests pass unchanged to the frozen v1.0 receiver. This intentionally conservative rule may hold valid bounds and unrelated fields. It does not interpret intervals, authenticate records, verify all code systems or perform full profile validation. Do not put real records through this prototype. The original experiment remains unchanged.

From this directory with Python and Node installed, run the following to replay and test the proposed path. Input to the wrapper is the original JSON array of requests, each with wire and session. Use null session for the fictional visit exercise.

```sh
python3 -B audit.py
python3 -B verify11.py
python3 -B -c 'import json,pathlib as p; d=p.Path("../../../projects/HI-05"); print(json.dumps([dict(wire=json.loads((d/"results/bundle-A.json").read_text()),session=json.loads((d/"session.json").read_text()))]))' | python3 -B receiver11.py
```

For external checks, use CPython 3.12 and [pilot dependencies](../../informatics/README.md) and append --external to each of the first two commands. [Saved full verification](verify11.log) compares all 51 direct fixtures and 50 eligible external reserializations to the unchanged receiver. All 101 prior outputs matched. Sixteen bound motion requests across both paths and one qualified duration were held. These include repeated cases. Have a separate developer evaluate false holds, legitimate conversions, unit changes, subsecond windows and multiple sources on unseen examples.

## Evidence checks

[Protocol](protocol.md), [pre-run hashes](freeze.sha256) and [saved audit](audit.log) identify the inspected version. [B02 original](../../../projects/HI-05/B02.md) remains unedited.

| Scope | Technical finding |
|---|---|
| [48 clean rows](../../../projects/HI-05/results/roundtrip.csv) | Matched source minute, device, start, end, packet counts and speed. Four pathways reuse twelve windows. Two zeros and one absence per path. Summed minute speeds 106.4 divided by 11 give 9.67 deg/s. Dividing by 12 gives 8.87. |
| [76 changes](../../../projects/HI-05/results/mutations.csv) | Each path returned 2 matches, 15 rejections and 2 source differences. Joined by writer and trial, 38 distinct writer-variant combinations matched the pilot labels. |
| [New receiver](../../informatics/results/trials.csv) | Of 40 motion cases including controls, schema rejected two, external parser rejected none, local receiver rejected 30 and four differed from source. For 11 visit cases the counts were 2, 1, 7 and 2 respectively. The layers cover different rules. |

[Observation obs-6](https://hl7.org/fhir/R4/observation.html#invs) and [absence vocabulary](https://hl7.org/fhir/R4/codesystem-data-absent-reason.html) support the original quantity and absence choices. [UCUM](https://ucum.org/ucum) identifies deg as a plane-angle unit. A fixed deg/s requirement and a particular reason are local rules.

## Prior work and novelty risk

Targeted full-text searches on 27 December 2026 were `site:pmc.ncbi.nlm.nih.gov FHIR wearable data accelerometer motion observation interoperability validation` and `site:pmc.ncbi.nlm.nih.gov FHIR wearable device Observation data transfer validation data quality standards interoperable loss`. Selected concrete wearable implementations. Excluded policy perspectives and gait reviews from these comparisons. [Existing search](../metadata/B02.json) and [supplemental Europe PMC metadata](comparators.json) retain identifiers. Both articles are CC BY. Neither MED record returned linked corrections or retraction publication types. Recheck publisher status before use. No datasets or figures reused.

* [Abedian, Yesakov, Ostrovskiy and Hussein, 2025](https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2025.1636775/full). [Full text](https://pmc.ncbi.nlm.nih.gov/articles/PMC12536430/) §§2.1.5, 2.2 and 3.3–3.5. Garmin transfer verification includes retrieval by identifier. Separate MORE JSON mappings include acceleration. This directly challenges novelty of wearable-to-Observation conversion. Retrieval alone cannot settle exact-value versus bound preservation. The portal and ethics narratives require separate scrutiny before any ethics comparison.
* [Wettstein et al., 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11624455/), Results → Data Model, Evaluation and Discussion → Limitations. Their R4 platform groups heart-rate measurements and aggregates activity over hourly windows. Evaluation includes 95 participants after questionnaire exclusions. The workflow depends on iOS and connectivity. The study offers implementation evidence far beyond these fixtures. Review linked profile and validation Appendix 3 before claiming a coverage gap.

**High novelty risk for an architecture claim.** Compare semantic loss following successful parsing across externally maintained receiving systems. Hide field-level truth from implementers until decoded records are frozen. Report false equivalence, rejected valid cases and explicit review holds separately. Expand searches for Quantity comparator handling and test suites. Keep B01 integration, B03 incoming quality, F01 workflow and G18 transfer semantics distinct. This screen establishes no priority claim.

## Venue assessment

**Provisional route.** JAMIA Open, Research and Applications. The [official instructions](https://academic.oup.com/jamiaopen/pages/general_instructions) support original informatics evaluation. The [journal](https://academic.oup.com/jamiaopen/pages/About) uses single-blind review. The research route needs stronger comparative evidence. Application Note would require public code.

- Research caps are 4,000 main words, 250 structured abstract words, four tables and six figures. References unlimited. Headings are Objectives, Materials and Methods, Results, Discussion, Conclusion, with Background and Significance also in the body. Current abstract has 194 whitespace tokens including labels and lacks separate Discussion. Two tables exist. Recheck final counts. Application Note has limits of 2,000, 150, two and three respectively.
- Double-space Word source. A compiled PDF is accepted for LaTeX. Supply verified author details, degrees, affiliations, corresponding contacts, up to five keywords and word count. Place editable tables at first citation. Separate figure files, legends at end, alt text, sequential citations after punctuation, cited supplements, acknowledgments, funding, interests and applicable ethics statements need inspection. Provide a lay summary up to 200 words by revision. No submission package validated.
- Significant human contribution, ICMJE criteria, CRediT roles and author confirmations remain open. Proposed order only, Jordan A. McGee then Edmund Gunn, Jr. AI cannot be an author. Disclose content, coding, data processing and other assistance in both cover letter and Methods or Acknowledgements. Historical draft reports AI design, analysis, implementation and writing. This review adds Codex literature screening, evidence checking, comparator testing, wrapper and technical notes. Prior tool history and human corrections remain unresolved. No blanket permission inferred from disclosure requirements.
- Account for related papers, previous reviews and prior public access. Reconcile the public repository, embedded studio and downloadable drafts. Preprint policy does not settle this overlap question. Supply review-only related material as applicable. Research route encourages public code and requires public access to referenced nonsensitive data. Plan an archive and availability statement with dataset identifiers. New deposits remain unauthorized. Current open-access fee, agreements, location discounts, licenses, waivers, templates and portal fields need confirmation. No payment or licensing authority.
- [JMIR Medical Informatics](https://medinform.jmir.org/about-journal/focus-and-scope) prioritizes measurable real-world relevance. [Publisher AI guidance](https://support.jmir.org/hc/en-us/articles/13387268671771-JMIR-Publications-Editorial-Policy-on-the-use-of-generative-AI-during-manuscript-preparation) requires dedicated submission and resubmission disclosure and asks for original AI conversations in a multimedia appendix. Completeness and confidentiality unresolved. Do not provide private correspondence. Deprioritize pending evidence and clarification.
