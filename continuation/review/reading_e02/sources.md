# E02 | Evidence and exclusions

Private targeted reading v1 • 1 January 2027 UTC. [Current lead entry](../primary/current.csv) · [original screen](../metadata/E02.json). No article text, equipment traces or human data imported. These checks do not establish research priority.

## A numerical ambiguity matters here

Sodhro AH, Sangaiah AK, Sodhro GH, Lohano S, Pirbhulal S. *An Energy-Efficient Algorithm for Wearable Electrocardiogram Signal Processing in Ubiquitous Healthcare Applications*. Sensors 2018, 18(3), 923. Published 20 March 2018. [PubMed 29558433](https://pubmed.ncbi.nlm.nih.gov/29558433/) · DOI [10.3390/s18030923](https://www.mdpi.com/1424-8220/18/3/923) · [PMC5876517](https://pmc.ncbi.nlm.nih.gov/articles/PMC5876517/).

* Full-text check in both publisher and PMC versions. Section 5, the two consecutive paragraphs discussing packet loss around Figure 13 immediately before section 6, gives **5.51% and 3.75%** for the proposed ETPC method in the chest-to-right-hip discussion. Both paragraphs give 2.87% for constant power. There is insufficient basis here to select one proposed-method percentage, infer a denominator or label either a typo. Agreement of the two hosts repeats the same text.
* This paper provides precedent for hardware, energy and loss comparisons. Neither percentage reveals a time-indexed loss pattern, status-notice delay, retry budget or deadline for four-position reports. Exclude both percentages from calibration and keep the ambiguity open for human review of figure labels, protocol, denominators, later versions and notices.

## A closer operational comparator

Tipparaju VV, Mallires KR, Wang D, Tsow F, Xian X. *Mitigation of Data Packet Loss in Bluetooth Low Energy-Based Wearable Healthcare Ecosystem*. Biosensors 2021, 11(10), 350. Published 23 September 2021. [PubMed 34677306](https://pubmed.ncbi.nlm.nih.gov/34677306/) · DOI [10.3390/bios11100350](https://www.mdpi.com/2079-6374/11/10/350) · [version history](https://www.mdpi.com/2079-6374/11/10/350/notes).

* Publisher full text, Figure 8(b), offline-mode paragraphs between Figures 9 and 10, Figure 10 and section 4. The host tracks absent indices, asks for stored records again, and queues remaining gaps until receipt. The paper separately discusses changing transmission frequency and bundling. Queueing and repeated requests are already established technical ideas.
* The end-of-session recovery condition differs from the exercise's fixed two opportunities. Neither a specific index tie order nor either of our report-priority rules is attributed to the article. The oldest comparator here is a transparent ordered queue. No inference about a real device's finite-deadline performance follows. Keep open the narrower question of which unit to attempt before missing status information arrives.

## Search and limits

1. Reopened the lead with PubMed, MDPI and PMC. Searched for wearable packet loss, BLE, queued re-request, delayed notices, missing packet index and retransmission deadline in PMC and publisher pages. Retained the closer source for a directly described recovery process. The other two saved hits, [fog framework, PMID 34884048](https://pubmed.ncbi.nlm.nih.gov/34884048/) and [optical link, PMID 26609417](https://pubmed.ncbi.nlm.nih.gov/26609417/), were excluded from calibration on indexed scope. Architecture or optical connectivity does not supply this four-position retry calendar.
2. Searched DOI plus correction, erratum and retraction terms. No matching formal notice was located. The lead version-notes page was inaccessible. The second article's indexed MDPI notes show the September 2021 PDF version of record and later HTML changes, including 20 August 2026. An HTML refresh alone cannot establish a correction. Direct history retrieval was limited. Verify both Crossmark records, dated versions and all notices before reliance.
3. The lead's PMC license and the second paper's publisher PDF identify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Verify attribution and third-party exceptions before any reuse. No illustrations, text blocks or raw measurements were copied. A human literature review should compare deadline-aware scheduling, partial feedback, non-speculative recovery rules and report-level utility under realistic overhead. This is a narrow technical screen, not an exhaustive search.
