# G05 | Targeted search and disposition

**Retrieval session, 1 January 2027 UTC.** The live web service provided indexed snapshots of public pages. Crawl dates vary. The date records access via the service. Only public terms were used. No article body, image or original table was saved or redistributed. This is a selective check of specific claims and comparator definitions. People must complete the full review, citation chasing, eligible study selection and interpretation.

## Sequence and exact queries

1. Visited both publisher policy pages and the society and publisher title pages in [routes.md](routes.md) before reading research sources. Also tried the queries below. Title-level conditions remain unconfirmed.
   - `site:tandfonline.com "Journal of Simulation" instructions for authors AI writing TJS M`
   - `site:tandfonline.com "Health Systems" thss20 author submission AI instructions`
2. Used the existing G05 identifier directly. Opened [PMC8939402](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/), [PMID 35340826](https://pubmed.ncbi.nlm.nih.gov/35340826/) and [Springer](https://link.springer.com/article/10.1007/s10479-022-04645-z). Inspected modeling assumptions, allocation equations, worked scheduling example, experiment design, overflow comparison, uncertainty experiments and limitations. The [separate PMC table page](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/table/Tab4/) and [publisher table page](https://link.springer.com/article/10.1007/s10479-022-04645-z/tables/4) did not open. The PMC main page rendered Table 4 inline. No automated XML retrieval was attempted.
3. Searched for a model that makes the start of recovery during a blocked transfer explicit. Prefer accessible primary papers that also state overtime, list completion or capacity assumptions. The following two queries were combined, with 14 displayed hits, no date restriction. This search was designed to challenge one simulation choice. It is insufficient to establish originality.
   - `"operating room" "PACU" "blocking" simulation "overtime" appointment start times operating theatre delays planned starts scheduled surgery fixed case lists recovery beds`
   - `"operating rooms" PACU blocking "buffer" planned scheduled start time scheduling simulation cancellation surgery recovery site:pmc.ncbi.nlm.nih.gov`
4. Checked identity, permissions, alternate access and notices through public publisher, author and archive pages. Used the following follow-ups. The three restricted correction searches did not identify a formal notice in the returned material. This does not exclude omitted updates.
   - `site:pmc.ncbi.nlm.nih.gov COVID-19 open access collection permissions May 2023 terms PMC use license`
   - `"10.1007/s10479-022-04645-z" correction retraction site:link.springer.com OR site:pubmed.ncbi.nlm.nih.gov`
   - `"Optimizing surgery scheduling under post-anesthesia care unit capacity constraints and random services durations" DOI author full text`
   - `"Heuristics for balancing operating room and post-anesthesia resources under uncertainty" DOI IEEE proceedings Winter Simulation 2008`
   - `"10.1007/s10479-022-04645-z" correction erratum retraction site:link.springer.com OR site:pubmed.ncbi.nlm.nih.gov`
   - `"Heuristics for balancing Operating Room and post-anesthesia resources under uncertainty" 10.1109 IEEE authors correction retraction`
   - `site:optimization-online.org surgical scheduling post-anesthesia PACU Yang Zhan Siqian Shen capacity OR blocking PACU`
   - `"10.1109/WSC.2008.4736243" correction OR erratum OR retraction site:ieeexplore.ieee.org OR site:informs-sim.org`
   - `"10.1016/j.cor.2025.107368" correction OR retracted OR erratum site:sciencedirect.com`

## Disposition of the targeted 14 hits

| Record in returned order | Basis and decision |
|---|---|
| 1. Iser, Denton and King, WSC 2008 | [Conference full text](https://informs-sim.org/wsc08papers/196.pdf#page=3) and [program](https://informs-sim.org/wsc08papers/abstracts08/HC.htm). Included for a specific blocked-room mechanism. IEEE Xplore document 4736243 and direct DOI link did not open. The proceedings PDF is the authority used. |
| 2. Zhan, Shen, Wan and Zhang, Computers & Operations Research 188 (2026), 107368 | [Author bibliography, item 4 at retrieval](https://public.websites.umich.edu/siqian/publications.html) identifies the [article](https://doi.org/10.1016/j.cor.2025.107368). The [publisher landing page](https://www.sciencedirect.com/science/article/pii/S0305054825003971) and DOI could not be opened in full. Metadata and snippet only. Keep open as a strong capacity and random-duration comparator. Do not assign a recovery rule or result. |
| 3–6. PMID 23304284, KU Leuven scheduling overview, Wiley 10.1155/2022/8635454, WSC 2014 index | Title and search preview only. Workflow planning, overview, delay attribution and a proceedings index did not verify a blocked-recovery clock. No direct comparison credited. |
| 7–8. ESMB 15(1) /002 and PMC7992985 | The first preview refers to other studies and needs a primary-paper check. [Augsburg](https://pmc.ncbi.nlm.nih.gov/articles/PMC7992985/) was considered earlier for appointment timing and was excluded here as duplicate prior work. |
| 9–12. ResearchGate algorithm entry, textbook mirror, abcdocz copy and SciSpace scheduling overview | Nonpublisher copies or discovery records. No methods extracted. The multiple-room algorithm needs original-source retrieval before deciding whether it competes directly. |
| 13. [PMC13562213](https://pmc.ncbi.nlm.nih.gov/articles/PMC13562213/) | A browser challenge prevented article access. Searches within that page for PACU and recovery reached only the challenge. No inference of absence. |
| 14. Michigan CHEPS 2015 poster | Poster lead only. No full study linked and verified in this pass. |

Ancillary searches produced directory entries and other scheduling papers on wards, intensive care or robust allocation. No further mechanism or numerical comparison was taken from snippets or secondary summaries. Reviewers should search citation indexes and the later full papers before making any literature coverage claim.

## Rights and status

* **Wang and colleagues.** Full article available through PMC, targeted sections read. Springer public page provided abstract and metadata with restricted full access. The [PMC article](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/) has a 2022 exclusive Springer licence notice with a pandemic-period condition. The current [NLM collection description](https://pmc.ncbi.nlm.nih.gov/about/covid-19/) and [FAQ, publisher table, Springer Nature row](https://pmc.ncbi.nlm.nih.gov/about/covid-19-faq/) indicate continued PMC and OA-subset access for that publisher. No permanent CC grant established for this article. Check current item-specific rights before reproduction. PubMed, PMC and the publisher pages inspected showed no correction or retraction flag. Crossmark history and the typeset PDF remain unverified.
* **Iser and colleagues.** Conference full text read for model rules and design. Page 1601 carries IEEE copyright. The program confirms presentation identity. Status and later proceedings corrections remain unverified at IEEE. No extract, figure or reuse permission supplied.
* **Other records.** Treat as discovery only with unverified licensing and notice status. In particular, a search preview is weaker than reading an abstract. No numerical evidence from these records entered the analysis.
