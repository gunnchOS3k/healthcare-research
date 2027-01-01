# Follow the sources behind 50 research questions

[Second-reader questions](guide.md) · [One row per candidate](candidates.csv) · [Reading priorities](priority.csv) · [Index relationships](metadata_check.csv) · [Earlier reading room](../primary/index.html)

**A private search extension, 1 January 2027 UTC.** This adds paths to potentially relevant articles. A title or index link cannot resolve the contribution, validity or publication readiness of a study. Keep every candidate on hold. The [original design](design.md), [title rule](shortlist.md), [second search](second.md) and [phrase correction](amendment.md) distinguish the first retrieval from subsequent decisions. No manuscript text was generated.

## How to read the lists

1. Pick the candidate in the guide. Compare the named question to the linked lead and its original exclusions. A cited article is an earlier reference in the seed record. A citing article lists the seed. The separate search does not assume a citation relationship.
2. Open the public record only when needed. Check the exact article, version, linked corrections or retractions, permitted reuse and full methods before using a number. A record with no indexed flag still needs verification. Keep a protocol, preprint and publication apart. Never infer outcomes from titles or grant relevance by association.
3. Record the study unit, setting, decision, comparator, clock, denominator, outcome and reason to include or exclude. Compare repeated records and overlapping samples. If reporting a missing comparator, repeat the searches with synonyms, additional indexes, time windows and documented independent judgments. An empty result here does not establish novelty.

## What was counted

| Retrieval | Counts and limits |
| --- | --- |
| [100 requests](routes.csv) to [Europe PMC](https://europepmc.org/RestfulWebService) | 50 distinct MED leads, two directions each. All responses contained as many records as reported. Ten reference and 28 citing searches returned zero. Eight leads had no returned records on either side. |
| [1,678 returned positions](positions.csv) | 1,370 references and 308 citations. Of these, 1,465 positions have a MED ID, seven a PPR ID and 206 no matched identifier. Across those categories 129 lack a title. |
| [Exact repeated identifiers](repeated.csv) | 1,445 distinct MED records. Twenty identifiers occur more than once and 19 connect more than one candidate. Shared citations do not imply identical hypotheses or samples. |
| [First reading queue](reading.csv) | 108 selected positions, 107 distinct MED records across 34 candidates. Three positions were also in the earlier title screen. Check the separate integrity flags before use. |
| [Supplementary topic pages](topic_pages.csv) | Sixteen searches, first 12 results at most. Twelve requests were corrected because a file reader removed quotation marks. Both versions are preserved. The valid pages return 189 positions. No pooling of result counts across attempts. |
| [Combined priority list](priority.csv) | 143 positions, 142 distinct MED records across 47 candidates. Of these 143 positions, eight were in the earlier title screen and five have no indexed abstract. Four require explicit correction inspection. No integrity exclusions are in this queue. B05, C04 and G03 require checks outside the title rule. |

The indicator for an earlier title screen uses an exact MED ID anywhere in the initial [263-position screen](../screen.csv). A record absent there may still appear in a later appraisal. Counts are retrieval counts. Terms are selected locally and can miss necessary evidence. The earlier seed selection includes adjacent, distant and excluded records. There is no inference about completeness or priority relative to unsearched databases.

## Corrections and versions

- The 43 batches returned metadata for 1,681 distinct MED identifiers. Direct fields from revised topic pages brought the audit to **1,762** identifiers. These include 88 records seen only on superseded pages. Their presence in the audit is historical. They cannot enter the combined priority list by that route.
- Thirteen records were flagged for exclusion. Twelve are on the C04 page associated with [retraction record 41640236](https://pubmed.ncbi.nlm.nih.gov/41640236/). In G06 a [correction](https://pubmed.ncbi.nlm.nih.gov/42545954/) and [retraction](https://pubmed.ncbi.nlm.nih.gov/42658836/) concern the same publication. A correction cannot override the later retraction. No initial lead is among these thirteen.
- The title-only scan located one [erratum in the E02 reference list](https://pubmed.ncbi.nlm.nih.gov/28300782/). It concerns another publication. Checking linked metadata also identified corrections attached to priority records [17391809](https://pubmed.ncbi.nlm.nih.gov/17391809/), [22854376](https://pubmed.ncbi.nlm.nih.gov/22854376/), [41713854](https://pubmed.ncbi.nlm.nih.gov/41713854/) and [42082412](https://pubmed.ncbi.nlm.nih.gov/42082412/). Require original notice inspection before relying on the affected results. A comment or prior preprint is a different type of link.
- G08 includes [PMID 31593271](https://pubmed.ncbi.nlm.nih.gov/31593271/), DOI 10.1001/jama.2019.11982. The linked [editorial](https://pubmed.ncbi.nlm.nih.gov/31593257/) is distinct from the [retracted 2018 trial publication](https://jamanetwork.com/journals/jama/fullarticle/2714645), DOI 10.1001/jama.2018.17933. The publisher reports that reanalysis reversed the primary result. Keep the [2019 report](https://jamanetwork.com/journals/jama/fullarticle/2752467) separate from that original and count neither as independent confirmation of the other. Do not import either estimate into a scheduling model.
- Inspect the relationship type, direction, affected quantities and source date. A relationship without a linked identifier is still recorded. The keyword screen may flag wording unrelated to a publication notice. Missing links, access barriers, relationship changes and incomplete indexing remain possible. No comprehensive correction audit, complete critical appraisal or human signoff has occurred.

## Reproduce offline

Use `python3 -B trace.py`, `python3 -B notices.py`, `python3 -B guide.py` and `python3 -B -m unittest discover` from this directory. The first three compare saved tables and notes. Only use their write option in a fresh version. The tests inspect route identifiers, counts, priorities, changed phrases, correction links and exclusions. Collection utilities are separate, require explicit network mode and are never part of verification. Reuse these observations for reproduction. Make a new dated search for an update. Bibliographic snapshots contain public metadata and response digests, without archived abstracts or manuscripts.

**Teaching challenge.** Why might an article with no matches in its title matter? Compare the indexed link fields with the title screen, then find one reason the displayed decision might be unmeasured. A valid answer distinguishes the study from its publication versions and identifies a needed field. One example is a cost-free flow comparison that never measures paid hours.
