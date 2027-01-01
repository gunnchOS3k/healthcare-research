# C02 • Prior work, access and exclusions

Public source checks, 1 January 2027 UTC, after the [venue screen](routes.md). Purpose limited to methodological comparison. Only the original fictional WR-02 values enter the calculations. No clinical data, paper text, signal recordings or pictures reproduced.

## Lead and comparators

**Scope of the existing lead.** Terranova R, Terravecchia C, Contrafatto D, Donzuso G, Cicero CE and Nicoletti A, *Journal of Neural Transmission* 133, 4391–4400, 2026. [Publisher version](https://link.springer.com/article/10.1007/s00702-026-03302-0), [PMID 42829400](https://pubmed.ncbi.nlm.nih.gov/42829400/), DOI 10.1007/s00702-026-03302-0. Full text, version of record 3 October 2026. Rights section states CC BY 4.0 subject to separate credits. In Methods, quantitative tremor assessment, the study analyzes gyroscope readings at 63.9 Hz, repeats 20-second trials, and uses power in a region near a spectral peak. The study examines an association. It supplies neither a known artificial frequency label nor a controlled timestamp error. Neither its procedures nor its measurements can establish accuracy, clinical relevance or a defensible threshold here. No extraction of individual data.

**What the alternative estimator does.** Zechmeister M and Kürster M, *Astronomy & Astrophysics* 496, 577–584, 2009. [Journal DOI 10.1051/0004-6361:200811296](https://doi.org/10.1051/0004-6361:200811296), [author version and metadata](https://arxiv.org/abs/0901.2573), [full author PDF](https://arxiv.org/pdf/0901.2573#page=2). The paper's §2, page 2 of the author PDF, fits a sinusoid and a constant by least squares and expresses normalized improvement in equations 4–5. Simply subtracting a mean does not orthogonalize the trigonometric columns. Our equal-weight fit uses residual norm on each retained set. Ranking agrees with normalized reduction for full-rank models with nonconstant observations at fixed times. Rank-deficient cases are fit using available directions and excluded from release. The score is neither a false-alarm probability nor a test of a physiological mechanism.

Direct retrieval of the journal HTML and PDF failed. Used the full arXiv author version tagged v1, 16 January 2009. Its rendered heading contains a 2024 date, which is not treated as a new publication. Confirm the journal text and version before relying on it outside the exercise. No republication rights assumed.

**Sampling geometry precedents.** Maciejewski MW, Qui HZ, Rujan I, Mobli M and Hoch JC, *Journal of Magnetic Resonance* 199(1), 88–93, July 2009. [PMID 19414274](https://pubmed.ncbi.nlm.nih.gov/19414274/), [publisher 10.1016/j.jmr.2009.04.006](https://www.sciencedirect.com/science/article/abs/pii/S1090780709001037). PubMed abstract and indexed publisher section on oversampling and the common divisor of sample times. The grid and the selected subset can produce different aliases. A nominal rate alone does not capture this structure. [PMC3108246](https://pmc.ncbi.nlm.nih.gov/articles/PMC3108246/) returned an access challenge and direct publisher opening failed. No full-text or reuse claim.

Rovnyak HB, Cullen LE and Rovnyak D, *Analytical Chemistry* 97(49), 27091–27101, December 2025. [PMID 41346268](https://pubmed.ncbi.nlm.nih.gov/41346268/), [publisher 10.1021/acs.analchem.5c03754](https://pubs.acs.org/doi/10.1021/acs.analchem.5c03754). PubMed metadata, indexed publisher abstract and introductory discussion of patterned subsequences. Sampling schedules that try to reduce coherent artifacts already exist. Full [PMC12713607](https://pmc.ncbi.nlm.nih.gov/articles/PMC12713607/) access challenged, direct ACS full text unavailable. Keep detailed algorithm, comparison values and rights open. The magnetic resonance applications motivate a check of timing choices, without providing a performance standard for the present scalar traces.

## Meaning for the research queue

The [prior timing study](../movement_tasks/design.md) already changed positions and interpretation of the clock. The added local comparison selects a fixed displacement schedule without using measurements, changes the fitting rule on the same inputs, then checks how much additional disturbance can be tolerated before a single result is withheld. The ranking rule is a finite heuristic. It is not a new periodogram or evidence of general superiority. Keep WR-01 rotation work separate. A human comparison still needs relevant acquisition and sampling proceedings, full versions of the abstract-level leads, off-grid and multi-component references, calibrated clock evidence, independent verification and an engineering rationale. No translational or priority claim.

## Search and notice limits

Targeted public searches below. Inspected publisher records, PubMed metadata and linked primary methods. Kept the supplied association as context only. Excluded [Gaussian channel capacity](https://ieeexplore.ieee.org/abstract/document/6484980) and [seismic sampling](https://pmc.ncbi.nlm.nih.gov/articles/PMC10708780/) at title or screen stage because their endpoints differ from identifying one frequency under a fixed move budget. No linked correction or withdrawal found in the viewed records or targeted searches. Search indexing, blocked views and incomplete notice coverage remain limitations. Recheck versions, publisher notices and specific rights before further use.

```text
"10.1007/s00702-026-03302-0" tremor site:pmc.ncbi.nlm.nih.gov OR site:pubmed.ncbi.nlm.nih.gov OR site:link.springer.com
"generalised Lomb-Scargle" floating mean least-squares Zechmeister Kürster frequency uneven times alias unweighted site:aanda.org OR site:arxiv.org
alias irregular sampling spectral window timing dither signal reconstruction sub-Nyquist gap alias sampling design irregular sampling alias phase jitter site:ieeexplore.ieee.org OR site:academic.oup.com OR site:arxiv.org OR site:pmc.ncbi.nlm.nih.gov
"Nonuniform sampling and spectral aliasing" greatest common divisor spectra site:pubmed.ncbi.nlm.nih.gov OR site:sciencedirect.com OR site:pmc.ncbi.nlm.nih.gov
"optimal" nonuniform sampling coherence periodic alias suppression sparse sampling subspace schedule spectral aliasing sampling design site:arxiv.org OR site:ieeexplore.ieee.org OR site:pmc.ncbi.nlm.nih.gov
"10.1051/0004-6361:200811296" site:aanda.org erratum correction "Lomb-Scargle"
"10.1007/s00702-026-03302-0" corrections retractions erratum site:link.springer.com OR site:pubmed.ncbi.nlm.nih.gov
"Nonuniform sampling and spectral aliasing" erratum correction retraction site:pubmed.ncbi.nlm.nih.gov OR site:sciencedirect.com
"generalised Lomb-Scargle" Zechmeister 496 577 doi site:aanda.org OR site:arxiv.org
"Zechmeister" "200811296" aanda Lomb-Scargle erratum correction site:aanda.org
"Decoherence Principles and Algorithms" scheduling NMR aliasing site:pubmed.ncbi.nlm.nih.gov OR site:pubs.acs.org OR site:pmc.ncbi.nlm.nih.gov
"worst" "spectral window" "sampling" optimise timing uneven schedules reducing alias amplitudes spectral window frequency scheduling observations alias site:academic.oup.com OR site:arxiv.org OR site:aanda.org
"10.1021/acs.analchem.5c03754" erratum notice correction retraction "coherence" site:pubmed.ncbi.nlm.nih.gov OR site:pubs.acs.org
"Decoherence Principles and Algorithms" "Abstract" sampling measures artifacts peak site:pubs.acs.org OR site:pubmed.ncbi.nlm.nih.gov
```
