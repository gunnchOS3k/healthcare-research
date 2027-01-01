# Initial comparison by decision, 27 December 2026

[Structured notes](notes.txt) are a second screen after the title search. Each entry maps to the selected PMID in [the research register](../papers.csv). Near means prioritize full text because at least one decision or mechanism overlaps. Adjacent means the study informs the setting or method. Distant indicates a weak comparison. Exclude refers to use as a direct comparator. None is a novelty verdict or a quality score.

The nine JSON records preserve public metadata, retrieval queries, timestamps and SHA-256 digests of normalized descriptions. For 49 of 50 records the initial screen used the beginning and ending of the indexed abstract plus title, followed by targeted review where documented elsewhere. E03 had no indexed abstract in this retrieval. These are short excerpts, not comprehensive extraction. Confirm the full methods, unit, sampling, validation, competing publications, version, corrections and rights at source. The human review is open for every entry.

For an authorized network refresh run `python3 -B read.py A` in this directory, replacing A with the relevant file stem, or use all. It requests published identifiers only. The optional record switch is for a new snapshot directory and refuses to overwrite. Do not use private author names, draft titles or unpublished material as queries.

## E03 additional evidence

On 27 December 2026 a targeted search for offline record synchronization and duplicate encounters located [Hosseini et al., document consolidation, DOI 10.1093/jamia/ocv084](https://pmc.ncbi.nlm.nih.gov/articles/PMC11740536/). The Methods describe combining records. The limitations describe one generator, a small synthetic evaluation and a gap between flagging a conflict and resolving it. De-duplication alone has precedent. Test delayed edits, version collisions and unresolved events after an interruption against a manual reconciliation rule. This is a related method, with a different document type and no verified equivalence to our restoration setting. Check linked updates and later work before using it as a citation.

For the rejected G20 lead see [replication evidence](../replication.md). QI01 remains a single case. An independent reproduction needs real independent work with permission to study it.
