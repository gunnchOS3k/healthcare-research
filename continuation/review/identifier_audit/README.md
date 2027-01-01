# Reading an article date

A year can refer to the proceedings volume, online release, print issue or database entry. A link to the right work does not resolve which date belongs in a reference.

## Try the two cases

1. [B05, line 72](../numeric_review/index.html#B05-72). Identify the pages, proceedings volume and stated publication month. Open the [PubMed record](https://pubmed.ncbi.nlm.nih.gov/41726443/) and compare each with the corresponding field. Which number cannot be reconciled? What else would you need before changing the record?
2. [G03, line 79](../numeric_review/index.html#G03-79). Look up [PMID 32284849](https://pubmed.ncbi.nlm.nih.gov/32284849/). What event does the original year describe? Would that year also identify the print issue?
3. The [two Monks entries](expressions.csv) share [one DOI](https://api.crossref.org/works/10.1080/17477778.2018.1442155). Does a citation to that work in another project constitute independent evidence? Check the publication dates before opening the [answer sheet](answers.md).

## Technical evidence

The 1 January 2027 snapshot covers [32 PubMed and three Crossref records](snapshot.csv), linked to 36 bibliography lines. The [field comparisons](expressions.csv) include 166 agreements, one volume conflict and one ambiguous date. Both exceptions occur in B05. The [cached article display and fresh index records](date_views.csv) disagree. The draft matches the cached display. Preserve both readings until the proceedings can be checked. Twenty-two page ranges and five article numbers agree. These are comparisons of selected fields. The date exceptions were previously known. See [the earlier screen](../dates.md), [design](design.md) and [source-by-source limitations](../ledger_sources/README.md).

The [line register](lines.csv) locates 305 digit-bearing expressions on 56 reference lines and 19 headings. It preserves 137 as context only, including order numbers, document codes, versions, addresses and agency report fields. The audit adds explicit locations to 22 references and eight headings that previously lacked detail records. For example, the number in obs-6 names a constraint. It has no arithmetic sign. QI01 is the document. G20 is a separate candidate named in its handoff.

For a local check, use `python3 -B locate.py` and `python3 -B -m unittest discover` in this folder. The [request log](requests.csv) gives the four public endpoints, dates and digests of the original responses. No abstracts or raw XML are embedded. To refresh independently, run `python3 -B extract.py` for URLs. Put new responses with the listed names in a separate folder and pass it to `python3 -B extract.py /path/to/folder` for comparison. Keep changed values as a new version.

The original registry, historical BibTeX and drafts remain unchanged. A source can be indexed, correctly dated and still irrelevant to a claim. Inspect the exact edition, supporting passage, author order, notices, permissions and target journal style. No submission or release follows.
