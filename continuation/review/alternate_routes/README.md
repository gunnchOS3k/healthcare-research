# Nine alternate publication routes • three historical drafts

[Outlet and AI requirements](review.md) · [Specific research questions](candidates.tsv) · [D02 release check](vintage.md) · [Nine route records](status.csv)

Private technical review, 1 January 2027 UTC. **No route is cleared.** Only three historical texts exist for this set. The other six remain research questions. Records for the primary venues are separate. Byline order is proposed only. No authorship or institutional affiliation is established.

| Original | Alternative | Finding in the preserved text |
| --- | --- | --- |
| [B02](../../../projects/HI-05/B02.md) | JMIR Medical Informatics | Four abstract labels, with no background and a singular conclusion. Three Markdown tables need editable counterparts. Nine relative links depend on the project folder. |
| [F01](../../../projects/DH-01/F01.md) | JMIR Formative Research | No background label. The design label and singular conclusion differ from the original-paper specification. Two grids and eight local links. The case requires workflow observations independent of the shared B02 data. |
| [D02](../../../projects/PH-01/D02.md) | Preventing Chronic Disease | Objective and design labels differ from the specified introduction and methods. No separately headed summary box. Check the chronic disease question and data clock alongside two tables and eight local links. |

The [text inventory](historical.csv) checks explicit headings. The [14 reference callouts](citations.csv) resolve to ordered numbers. Verify bibliographic accuracy, versions and citation style separately. [Twenty-five relative links](local_links.csv) resolve in this tree. They will not travel automatically with one document. A readable link is not permission to transmit it. The texts have eight earlier repository appearances in total. Preserve the exposure review and resolve whether shared versions, datasets and outputs are compatible with the chosen policy.

All 96 entries from the dated [technical task inventory](../provenance_update/export/tasks.csv) for this subset leave a complete prompt and editing chain unestablished. This subset is not a complete record of assistance. Do not assemble a transcript from guesses. Preserve human review, historic version identification, confidentiality, source permissions and authorization as separate conditions.

## Run the checks

Use `python3 -B check.py`, `python3 -B vintage.py` and `python3 -B -m unittest discover` here. Only the explicit write option replaces these derived tables. Abstract and main-text counts include visible words and numbers, exclude Markdown link destinations, and stop the main text before the transparency or reproducibility section. Treat counts as a screen. They are not native word processor measurements or a test of scientific adequacy. The scripts neither revise documents nor connect to external services.
