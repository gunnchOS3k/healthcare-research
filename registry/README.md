# Research catalog

Browse [120 projects in 24 programs](projects.csv), [50 possible papers in seven series](manuscripts.csv) and [proposed designs for each paper](study_designs.csv). [Eighteen study packages](cases.csv) connect each reference project to a working draft, raw inputs and interactive results. QI01 is a component of the proposed G20 paper. It does not add a 51st candidate. The catalog retains broad working titles while individual drafts narrow their claims to the available evidence.

Filter projects by `priority` for a starting sequence or by `flagship` to explore one area.

## Where to start

| Priority | Project | Related paper | Decision or question |
| --- | --- | --- | --- |
| 1 | [HA-01](../projects/HA-01/) | A02 | Where would an extra resource cut waiting most? |
| 2 | [HF-01](../projects/HF-01/) | A05 | Keep manual coordination, subscribe to a bed board or buy one? |
| 3 | [HW-01](../projects/HW-01/) | A04 | Does unit mix change the apparent pattern of staff exits? |
| 4 | [HQ-05](../projects/HQ-05/) | QI01 under G20 | Which checklist meets both the completion and time targets? |
| 5 | [DH-01](../projects/DH-01/) | F01 | How many reviews does batching save, and how long must reviewers wait? |
| 6 | [PH-01](../projects/PH-01/) | D02 | Where are households less likely to have a vehicle, and what can that tell us about access? |
| 7 | [AI-01](../projects/AI-01/) | B05 | Which forecast misses demand in small service areas? |
| 8 | [HW-02](../projects/HW-02/) | G03 | When should shifts overlap at the same scheduled pay? |
| 9 | [SC-01](../projects/SC-01/) | G01 | Which reorder rule holds up when both suppliers run late? |
| 10 | [HI-05](../projects/HI-05/) | B02 | Can a receiver distinguish missing data from a measured zero? |
| 11 | [CP-02](../projects/CP-02/) | G09 | Which partnership adds the most reach after removing overlap? |
| 12 | [EX-01](../projects/EX-01/) | A01 | Does the capacity choice change when bays share a turnaround crew? |
| 13 | [WR-01](../projects/WR-01/) | C01 | Which measurements survive orientation changes and signal loss? |
| 14 | [HI-03](../projects/HI-03/) | B03 | Can duplicate readings make an incomplete minute look usable? |
| 15 | [PH-02](../projects/PH-02/) | D01 | Where do low subscription and device access rates coincide? |
| 16 | [OR-01](../projects/OR-01/) | G05 | Which buffer balances overtime and cancellations when recovery beds are scarce? |
| 17 | [VC-01](../projects/VC-01/) | G04 | Can a positive annual margin coexist with a cash shortfall? |
| 18 | [RA-02](../projects/RA-02/) | G13 | Which affordable proposals can start by their deadlines? |

DH-01 can branch into **WR-01** to characterize the motion signal and **HI-05** to study information exchange. These are separate projects. The reference study can run with supplied synthetic observations.

## Reading and maintaining the tables

The tables use UTF-8 CSVs. Import identifiers as text to preserve leading zeros. Keep IDs stable when questions change.

- **Source fields.** The December 2026 *Healthcare research & career exploration* selection brief supplies `id`, `title`, `description`, group numbers or letters and names (`program_id` and `program`, or `series_id` and `series`). `source_page` points to the original printed page. Projects span pages 3–14 and papers span pages 16–24.
- **Planning fields.** The proposed `question`, project `artifact`, `flagship`, `priority` and manuscript links are editorial choices. Blank priority means unscheduled. An artifact describes the planned output. Consult each project folder for what currently exists.
- **Relationships.** Split `project_ids` at each pipe (`|`) and join to project `id`. The first ID is the proposed starting project. Additional IDs suggest extensions or shared methods. A link alone establishes neither a prerequisite nor evidence used in a paper. Standalone projects can yield useful portfolio work without a manuscript.
- **Study designs.** Join `study_designs.csv` to `manuscripts.csv` by `id`. Each row proposes a comparison (`design`), required inputs (`data_needed`) and one risk to interpretation (`main_threat`). Verify permissions, data availability and feasibility before proceeding. Some designs extend beyond current evidence. D02 uses modeled routes to fictional hubs. An empirical extension needs verified transit schedules and actual service locations.
- **Possible mergers.** `overlap_ids` lists related paper IDs separated by pipes. Links run in both directions. A blank field leaves overlap open for review. Compare the question, evidence and audience before treating two papers as separate contributions. A04 and G14, for example, may fit one study if the second adds only a cost calculation to the first.
- **Progress.** Project `technical_status` distinguishes a plan (`planned`), a limited exercise (`pilot`) and a worked model (`reference`). Manuscript `manuscript_status` distinguishes a proposed topic (`candidate`), a study plan (`protocol`) and an early text (`working draft`).
- **Accountability.** Track `review_status` and `release_status` independently. Entries start `unreviewed` and `private`. The `proposed_authors` column records the requested byline in order. The `authorship_status` field distinguishes an unassigned proposal from a proposed byline. For G20 it applies only to QI01. Confirm contributions and obtain author approval before marking authorship final. Personal learning records stay outside these tables.

| Flagship filter | Proposed home | Program prefixes |
| --- | --- | --- |
| Executive | Healthcare Executive Command Center | HA, HF, HW, HQ, HS, EX, SC, PE, VC, FS, RA, OR |
| Informatics | Health Informatics Research Laboratory | HI, AI, DH, HG, HC, HE |
| Biomedical | Edge I/O Biomedical Research Laboratory | WR |
| Population | Population Health and Global Healthcare Observatory | PH, HP, GH, SP, CP |
