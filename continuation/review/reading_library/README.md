# Reading library · Four decision studies

Private technical supplement reviewed 1 January 2027 UTC. The [catalog](library.csv) distinguishes four existing leads, seven retained comparisons and one retrieval priority. Each row links the source used for bibliographic identity and the evidence version inspected. It records the actual access level, locator, question, rights, notice screen and withheld fields. No abstracts or article files are stored.

**Choose one BibTeX view.** [Comparators](comparators.bib) adds only the seven retained comparisons to the [existing lead index](../primary/leads.bib). [Standalone view](library.bib) covers all eleven retained records, including the four unchanged lead keys. Combining those two views would duplicate seven items. [Watch file](watch.bib) keeps Zhan separate for retrieval. These are reading aids. Human authors must select, verify and interpret their own sources.

| Study and underlying reading | Lead identity and access | What the closer source contributes |
|---|---|---|
| [A02](../reading_a02/README.md) · [log](../reading_a02/sources.md) | [Hoot 2008](https://pubmed.ncbi.nlm.nih.gov/18387699/), indexed abstract | [Hoot 2009](https://pubmed.ncbi.nlm.nih.gov/19716629/) examines other sites. Different DOI, author list and outcome comparisons. [Gokalp](https://purehost.bath.ac.uk/ws/portalfiles/portal/227014119/Gokalp_IJIETAP_Proofread_combined_clean.pdf) addresses reassignment directly in the peer-reviewed repository version. |
| [D02](../reading_d02/README.md) · [log](../reading_d02/search.md) | [Bielski](https://pubmed.ncbi.nlm.nih.gov/41048154/), abstract and indexed article sections. Withhold final pagination and issue. | [Adelhütte](https://link.springer.com/article/10.1007/s00291-024-00788-6) discusses uncertain return times. Retain 2025 issue year and separate 2024 online date. [Gkiotsalitis and Alesiani](https://ris.utwente.nl/ws/portalfiles/portal/118418865/main.pdf) concerns timetable robustness. The inspected copy calls itself a preprint. |
| [E05](../reading_e05/README.md) · [log](../reading_e05/sources.md) | [Fang](https://pubmed.ncbi.nlm.nih.gov/41135583/), abstract and figure captions. The exposure definition remains unresolved. | [Lyon](https://pmc.ncbi.nlm.nih.gov/articles/PMC10322225/pdf/#page=6), full main PDF, distinguishes formal return from repeat work. [Russell](https://pubmed.ncbi.nlm.nih.gov/37036406/), abstract, distinguishes capture and labor. The linked [Potter commentary](https://pubmed.ncbi.nlm.nih.gov/37310990/) is a separate item. |
| [G05](../reading_g05/README.md) · [log](../reading_g05/search.md) | [Wang](https://pubmed.ncbi.nlm.nih.gov/35340826/), targeted full article sections in [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC8939402/) | [Iser](https://informs-sim.org/wsc08papers/196.pdf#page=3) treats time in a blocked room explicitly. The [conference program](https://informs-sim.org/wsc08papers/abstracts08/HC.htm) and PDF agree on identity. [Zhan](https://www.sciencedirect.com/science/article/pii/S0305054825003971) remains metadata only. |

## Verification limits

- The [50-lead register](../primary/register.csv) matched four rows by normalized title, DOI, PMID and PMCID. No retained comparison or watch item duplicated a lead, and none of these twelve matched the [55 original entries](../../../registry/sources.csv). This check uses exact normalized fields. Translations and alternate-title versions still require review.
- Seven PubMed headers, including an indexed extract for Hoot 2008, supplied seven DOI and archive-ID pairs. Blank PMID or PMCID means unconfirmed. University covers support both deposited transport and staffing citations. The [publisher’s indexed listing](https://www.sciencedirect.com/science/article/abs/pii/S0305054825003971) and [author list, item 4](https://public.websites.umich.edu/siqian/publications.html) support Zhan’s 2026 volume and article number. No full-text inference follows.
- [DBLP](https://dblp.dagstuhl.de/rec/conf/wsc/IserDK08.html) lists Iser’s provisional DOI. [IEEE](https://ieeexplore.ieee.org/document/4736243), the DOI link and Crossref did not return the metadata here. The identifier remains outside the BibTeX DOI field. The proceedings spelling and pages are used. Numeric issue for Adelhütte and unconfirmed dates and expanded names are withheld.
- The linked study logs document targeted notice searches. The additional metadata pass found no specific correction or withdrawal in the retrieved material. Some records were accessible only as indexed extracts. Publisher version histories and reuse clearance remain open. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) and [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) apply only as identified on individual copies. Online access alone supplies no reuse decision.
- OpenAI Codex, GPT-6, assisted metadata comparison, export and tests. The existing outlet holds remain in place. This record grants no authorship, publication approval or permission to distribute material.

## Offline checks

Run in this folder with standard Python. [Recorded checks](checks.txt) include duplicate and altered-ID failures, author counts, withheld fields, BibTeX parsing and fresh byte reconstruction. Verification checks local consistency. It does not repeat live searches.

```sh
shasum -a 256 -c inputs.sha256
python3 -B verify.py
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```
