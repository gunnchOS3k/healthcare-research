# Which Oxford route can the evidence support?

**All 18 routes remain on hold.** This private check compares seven historical teaching drafts and 18 technical results with two journals' requirements. Eleven candidates have no inventoried standalone text. Their length, wording and file preparation remain unassessed. The four alternate routes retain that status.

1. Locate an ID in [routes.csv](routes.csv) for the venue, role, historical file and the follow-up table actually checked. Open the corresponding [case decision](cases.tsv) for the evidence still needed.
2. Use the [dated requirements with official links](requirements.md) to distinguish initial, revision and later obligations. The research categories are comparison formats only. Confirm fit and all human decisions before any work on a submission.
3. For existing texts use [drafts.csv](drafts.csv) to locate each item by line. Check [earlier versions](versions.csv), [direct dependencies](dependencies.csv) and [shared files](reuse.csv) before claiming independence, originality or accessibility.

Checked 1 January 2027 UTC. No manuscript text, title page, cover letter, declaration or submission package was created or revised. This review neither changes the reference results nor grants permission to post data or code.

## What changes the decision

| Route | Existing evidence | Concrete hold |
|---|---|---|
| JAMIA Open primary B02, B03, B05, F01 | Abstract proxies respectively 198, 188, 183 and 185 words. Tables 3, 2, 2 and 2. All fit the research size proxies. | Each would exceed the Application Note abstract limit. B02 would also exceed its table limit. None has the five requested abstract labels in order, a dedicated background and significance heading, or a detected public repository URL on the screened hosts. All nine tables lack numbered caption and prose markers. Check the actual software contribution and whether required public access can ever be authorized. |
| JAMIA Open primary B01, B04, D03, D04, G16, G18 and alternate G19 | Seven technical tables, no standalone files. | Establish the distinct informatics contribution in each [decision row](cases.tsv). Keep G19's historical conference and [possible replacement](../reading_g19/routes.md) separate from its identified Oxford alternate. |
| Health Affairs Scholar primary D01, D02, G09 | Title lengths 68, 87, 72. Abstract proxies 151, 174, 129. All five tables precede discussion. D01 has two numbered captions and one numbered prose callout. D02 has two captions and no detected prose callout. G09 has neither marker. | Check end placement and missing references. D01 and G09 lack visible abstract labels. Check structure by content. G09's 129 words alone do not decide eligibility. D02 lacks a standalone conclusion heading. No marked takeaway block found. |
| Health Affairs Scholar primary G15 and alternates F03, F04, G07 | Four technical tables, no standalone files. | Specify who can act on the evidence. Resolve G15's opportunity denominator, F03's service-specific coding, F04's load assumptions and G07's local service floor before deciding whether the policy contribution warrants this route. |

No top-level Word or LaTeX source appeared beside these seven Markdown files. All show the requested **proposed** order, Jordan A. McGee then Edmund Gunn, Jr. This establishes only a text marker. All seven have an AI-related marker and lack detected corresponding contact, keyword and dedicated statement headings under the inspected patterns. Several include combined disclosure sections. Read those sections directly before judging their substance. No checked package or verified attestation appears in the [working ledger](../venue_status.csv).

## Related work can be invisible from the text

- **B02 and F01** each link the same 12 synthetic windows. [HI-05](../../../projects/HI-05/run.py) line 43 and [DH-01](../../../projects/DH-01/run.py) line 121 identify the input. Preserve the difference between round-trip fidelity and delayed review. Do not count these as two independently sampled streams.
- **D02 and G09** use byte-identical public tract inputs, including household and vehicle fields. [PH-01 line 130](../../../projects/PH-01/run.py) reads that file even though D02 links other analysis files instead. [CP-02 line 23](../../../projects/CP-02/run.py) reads it too. For Scholar, review both related objects and explain their separate questions before making an originality declaration.
- **D01** uses a different [input at PH-02 line 167](../../../projects/PH-02/run.py). It shares all 206 geographic IDs, names and coordinates with both other tract files. The remaining measure fields differ. That is a shared geography finding. It does not establish independent populations, identical analyses or 206 eligible populated tracts.

The seven drafts contain **53** relative link occurrences, including **32** CSV or JSON links. All resolve locally. This check covers literal links and five selected run-script dependencies. It cannot establish archival availability, licenses, transitive completeness or reuse rights. Validate the actual referenced versions and [practice input scope](../source_rights/README.md) separately. No external repository was tested here.

## Version and human review

The [prior inventory](../../records/prior_versions.csv) records 14 candidate snapshots across nine distinct digests. Twelve match one of the seven protected files. D02 and F01 each have one earlier digest without a detected plain-text byline. Preserve these differences for human comparison. The historical observation of a public remote does not establish exposure dates, downloads, authorship or preprint status. These counts concern the seven manuscripts only.

The [earlier AI register](../AI_use.csv) has 79 rows for these IDs, including seven inherited entries with unresolved versions. That register does not enumerate all later activity. Include the [subsequent activity record](../../records/ai-20270101.md) and this review in any future reconciliation. This check used Codex for instruction retrieval, source inspection, scripting, testing and technical notes. No exact build, human verification or author contribution inferred. Human research oversight, contribution and approval evidence, AI-use history, ethics determination, fees, rights, prior posting classification and final package review all remain open.

## Recheck offline

Use Python 3.9 or newer from this folder.

    python3 -B preflight.py
    python3 -B -m unittest discover -v
    python3 -B preflight.py --emit reuse.csv

The default compares all five generated tables byte for byte. The last command prints one rebuilt CSV to standard output. Seven tests cover route membership, missing versus existing texts, version counts, local references, shared inputs, failure cases, thresholds and deterministic replay. See the [design](design.md). No network or third-party libraries are needed. The checks cannot detect changes to live instructions.

**Reading the counts.** Historical paths start at the private project root. Follow-up paths start at continuation. Blank marker columns mean no pattern detected or inapplicable. Line numbers are one-based. JAMIA Open counts use visible word tokens excluding Markdown tables from the body proxy. Scholar uses whitespace tokens through the pre-reference file including the title, tables and abstract. They reproduce the earlier [informatics](../policy_informatics/format.csv) and [policy](../policy_access/preflight.csv) checks, with distinct methods. Do not compare these proxies across titles or use them as certified final counts. Caption and prose checks target the English singular table label followed by digits. Repository markers cover GitHub, Bitbucket, GitLab and Zenodo HTTPS or HTTP URLs. The links and headings scan assumes the observed Markdown conventions.

**Practice.** A reviewer sees no direct tract link in D02 and concludes that the Scholar related-material question is resolved. What evidence would change that judgment?

**Check.** Trace the D02 and G09 source lines above. Confirm the 206 matching keys and equal hashes, then contrast D01's shared keys with its different measurements. Request a human account of the related versions and their distinct questions. Shared bytes alone cannot decide whether the work duplicates an earlier contribution.
