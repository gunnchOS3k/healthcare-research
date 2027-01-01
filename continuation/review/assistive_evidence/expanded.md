# C04 • The remaining 31 results

Follow-up on 1 January 2027 UTC. The [initial 12-result check](screen.tsv) remains intact. The [expanded Europe PMC request](https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=SRC%3AMED+AND+%28TITLE_ABS%3Agesture+OR+TITLE_ABS%3Aswitch%29+AND+%28TITLE_ABS%3A%22assistive+technology%22+OR+TITLE_ABS%3A%22human+computer+interaction%22%29+AND+%28TITLE_ABS%3Adisability+OR+TITLE_ABS%3Aimpairment%29&resultType=core&format=json&pageSize=100) changed only pageSize from 12 to 100. After a web viewer failure and a local name resolution failure, a permitted direct public request returned HTTP 200. [The metadata projection](expanded.json) preserves request, version, time, identifiers, titles, publication types, presence of an abstract and returned notice links. Abstracts and raw responses are omitted.

**All 43 hits were screened.** All PMIDs and case-normalized DOIs are unique. The first 12 match the [earlier query](../citation_paths/corrected/C04.json) in exact order, PMID, DOI, title, year, publication type list, abstract presence and linked identifiers. [Per-record decisions](review.tsv) give original rank and linked PubMed records. No new relevance judgments were drawn from retracted studies.

| Status | First 12 | Additional 31 | Total |
|---|---:|---:|---:|
| [Special-issue retraction](https://pubmed.ncbi.nlm.nih.gov/41640236/) | 12 | 18 | 30 |
| [Separate retraction](https://pubmed.ncbi.nlm.nih.gov/38125707/) | 0 | 1 | 1 |
| [Erratum](https://pubmed.ncbi.nlm.nih.gov/34916864/) | 0 | 1 | 1 |
| No linked notice returned | 0 | 11 | 11 |

The initial notice lists 32 PMIDs, 30 of which appear in this search. The two others lie outside the returned set. The separate retraction identifies [35237390](https://pubmed.ncbi.nlm.nih.gov/35237390/) and the erratum identifies [34866955](https://pubmed.ncbi.nlm.nih.gov/34866955/), each cross-checked against PubMed's indexed reverse PMID and DOI. The corrected smartphone review was excluded as secondary evidence. No returned notice is a metadata observation, without certification of current publication status.

## Two additional primary sources worth retaining

* [Environmental controls, PMID 30646915](https://link.springer.com/article/10.1186/s12984-018-0477-5). Figure 3 and the second-session methods distinguish movement to a grid cell, a separate confirmation signal, and a return gesture to leave an unwanted choice. Figure 4 and Discussion compare prediction-assisted and manual navigation in a simulated home environment. Menu steps and task time cannot establish a false approval rate. This is a direct precedent for separating target acquisition, confirmation and recovery.
* [Vocal switch case series, PMID 41915902](https://rehab.jmir.org/2026/1/e75626). Methods on switch efficacy, Results on Hummingbird switch efficacy and Figures 3–4 separate response to intended vocalization from rejection of unintended sounds. The investigators recorded outcomes during a game. The specificity denominator is true negatives plus false positives. The task and activation channel differ from WR-04. No calibration or pooling is justified.

For the other ten nonretracted records, the abstract screen kept three as context and excluded seven, including the corrected review. Topic matches alone cannot identify unintended activation under a second response. The three independently found comparators in [the initial review](sources.md) are outside this query's 43 records. This was one fixed MED query, without a systematic literature search or a full-text review of every result. Recheck notices, relevance and rights before any use. No person, institution or device was evaluated here.

Run `shasum -a 256 -c expanded.sha256`, `python3 -B expand.py` and `python3 -B -m unittest discover -v` locally. They verify the stored review offline. A later retrieval may change order, return new records or supply different notices.
