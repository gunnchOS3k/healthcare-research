# What the original references support

Private reference review · 1 January 2027 UTC

**Start with a claim.** In the [number index](../numeric_review/index.html), choose a document and filter for references. Open that entry’s evidence review. Compare the setting, unit and time period in the primary source with the decision in the teaching exercise. Record any missing text, different denominator, correction or unresolved edition before relying on a comparison.

| Evidence review | Source records | Example of a boundary |
|---|---:|---|
| [Operations and staffing](ops/README.md) | 9 | Completed stays and waiting time for all arrivals do not have the same denominator. |
| [Access and population](access/README.md) | 14 | A tract coordinate cannot verify a trip from a household to an appointment. |
| [Finance, purchasing and grants](finance/README.md) | 10 | A series of unusually delayed claims cannot establish the typical settlement lag. |
| [Workforce, measurement, forecasting and quality](methods/README.md) | 22 | A published sample size belongs to the cited study. A synthetic teaching example has no recruited sample. |

## Reconciliation

The [citation table](citations.csv) records the document, candidate, reference number, original bibliography line, in-text locations, source key, route and file hash. The [source table](sources.csv) keeps earlier metadata and notice fields separate from the dated reviews above. [Original registry](../../../registry/sources.csv) · [Original bibliography](../../../registry/library.bib) · [Prior source screen](../source_screen.csv).

- The 18 originals have 56 numbered bibliography entries cited on 30 distinct narrative lines. A02 uses linked names and years. The other documents use bracketed numbers. D02’s five entries follow a combined transparency and references heading. The earlier 51-line reference category missed them.
- D02 entry 3 links the household vehicle table **and** its summary file guide. Splitting those gives 57 links to the 55 registered records. The Indiana tract file is shared by D02, D01 and G09. One D02 link goes to its agency landing page, so the exact file version still needs confirmation. The remaining 56 associations use 52 direct registered URLs and four DOI matches.
- There are 52 distinct normalized registry URLs. Pairs of registry keys share the Monks reporting guide, the ACS household vehicle table and the ACS statistical testing instructions. The URL count is neither a unique-study count nor evidence of independent replication.
- The source tables preserve version differences and incomplete access. The [date record](../dates.md), comments, missing identifiers and article-versus-issue dates require human review. Do not infer the absence of later notices from this targeted screen.

## Rebuild and limits

From this folder use `python3 -B map_sources.py` and `python3 -B -m unittest` for offline checks. The mapper uses the current historical line index. Generate only in a reviewed version after preserving edits. Evidence pages record primary links and access limitations. The offline test checks these local references, original hashes, registry and bibliography keys, marker locations, repeated-source handling and one-to-many relationships. It cannot establish that a publisher has not issued an update.

[Venue records for this work](../numeric_review/design.md) apply. No manuscript or original source file was revised. All proposed author contributions, exact versions, suitability for citation, licensing, full reports, disclosure, methods and release decisions remain open. No submission or outreach occurred.
