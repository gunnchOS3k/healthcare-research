# What evidence travels with a practice assignment?

Private G3 audit · 1 January 2027 UTC · AI-assisted technical work

**All 120 assignments trace to local inputs. No assignment has human G3 clearance from this audit.** The [handoff](../../inputs/handoff/Codex_Healthcare_Continuation.md) asks about data provenance, permitted use and ethics. A correct source link addresses only part of that question. Keep all work private. The [earlier visibility record](../../records/privacy.md) takes precedence over any historical label about public access.

[120 project decisions](evidence.csv) · [File origins](lineage.csv) · [Shared inputs](shared.csv) · [Outside sources and scope](sources.md) · [Checks](controls.csv)

## How to use this review

1. Select a project in **evidence.csv**. Compare its assignment, original case relationship, primary exercise table and linked decision. Use the limitation to identify one claim the package cannot support. A linked table is an instructor or supplemental result. It is outside the assignment's data files.
2. Match its ID and member name in **lineage.csv** to the [input catalog](../../catalog/inputs.csv) for the version. Paths within the tables start at `continuation/`. The prefix `../projects/` refers to the preserved originals. The file map identifies the direct local copy and any tested construction path. Blank reconstruction means that an upstream generator was not replayed here.
3. Check the [outside sources](sources.md) when the packet includes real geographic or institutional information, public definitions, or a survey figure. Read the human review route below before proposing an extension. No personal or workplace records should be brought into this exercise.

## Decisions that change when the source changes

- **A project ID can refer to different input versions.** Sixteen of the 18 original cases retain their exact data members. PH-02 keeps its original tract extract and adds variance replicates. HA-01 instead uses a rounded 45-visit teaching day. The historical HA-01 list has 28 visits. All 28 match the first usual EX-01 day at six printed decimals. Treat those two historical examples as overlapping. Do not count the newer day as an independent facility.
- **A renamed file does not create a second sample.** The 171 data members have 163 distinct byte sequences. Seven groups contain 15 occurrences spanning 12 projects. PH-01 and CP-02 share a tract file with CP-01 under a different filename. The other CP-01 table also occurs in PH-02. The 206 tract identifiers, coordinates, household totals and corresponding total margins align. Five tracts have zero estimated households. All 16,480 paired variance denominators agree. These checks cannot recover joint household attributes.
- **Different bytes can still share a cause.** The eight HA-04 discharge rows also appear in HA-03. Recomputing both travel assumptions from those eight rows recovers all 16 FS-02 release times. Byte grouping alone would miss that dependency.
- **Source context is not a record count.** The catalog has 110 synthetic assignments and 10 with outside inputs or definitions. Five involve agency aggregates, one consists of directory references and four use public definitions. One of those four, GH-03, contains an actual US survey estimate. Only its five test rows are invented. The Canadian value stays blank. Eleven decision links carry public context because GH-05 adds external definitions to fictional groups.
- **A script is stronger evidence of construction than a label.** Isolated runs of 15 pinned fixture scripts regenerated 31 files in 24 assignments byte for byte. Two more synthetic files were independently recalculated for HA-01 and FS-02. The 124 ordinary scenario files without a generator replay include CP-02's fictional partners. Other materials are separately described in the file map. An untested fixture is supported by local documentation and matching bytes only. No independent origin, rights or privacy certification follows.

## Questions for the human reviewer

The `human_review_route` in the project table selects a starting point. Add other topics when risks overlap. The question concerns the proposed next use. No testing, linkage, data collection or contact is authorized here.

| Route | Evidence needed before a change of use |
|---|---|
| area | Fix the geographic frame, source edition, intended aggregation and treatment of sparse cells. Document why linkage is needed and whether it could single out households. |
| facility | Check the agency release, reporting windows, suppression reasons and whether the contemplated comparison is supported. Review risk of mislabeling providers. |
| directory | Check dates, permitted page capture, source-specific terms, changes and independent coding. Separate missing information from missing service. |
| survey | Verify matching items, populations, weighting, restrictions on extracts and treatment of unmatched values. |
| policy | Confirm source edition, jurisdiction, exceptions and the exact intended use with a qualified reviewer. Verify reuse terms for any excerpt. |
| worker | Identify the data custodian and proposed audience. Address voluntary participation, manager access, employment consequences and small-group inference. |
| sensor | Specify the collection purpose and whether traces or timestamps can reveal identity or routine. Review consent, custody, retention and withdrawal. |
| user | Review recruitment, accessibility, grading or service consequences, recording and separation of feedback from identity. |
| research | Verify sponsor and institutional scope, document access, reviewer conflicts and what evidence could establish an actual decision. |
| system | Define the authorized environment, access and deletion boundaries, third-party dependencies and record-handling responsibilities. |
| terms | Verify use rights for contracts, prices and financial or partner data. Establish who may review or disclose them. |
| flow | Specify minimum event detail, whether linkage is necessary, possible harms of small-group comparisons and who controls operational data. |

For every proposed change, record the purpose, version, steward, audience, permitted transformations, retention plan and evidence for any needed institutional or ethics determination. The route is a prompt. A synthetic label, existing public listing, score, source license or exact computational match cannot decide this review.

## One practice challenge

A reviewer offers three independent confirmations of travel need by counting PH-01, CP-02 and CP-01. Check the file map and shared groups. What additional evidence would defend an empirical claim?

**Check your reasoning.** Three appearances of the vehicle file contribute one extract. CP-01 adds different measures for the same geographic frame. CP-02 adds fictional sites. None measures actual trips. Specify the target trip, event window, geographic coverage, provenance and permission for appropriately aggregated travel evidence before proposing that claim.

## Recheck locally

Use standard Python 3.10 or later from this directory. No downloads or new libraries are needed.

```sh
python3 -B run.py
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

[Protocol](protocol.md) · [Input versions](freeze.txt) · [Pinned fixture scripts](generators.sha256) · [Audit](run.py) · [Independent controls](checks.py) · [Tests](test_source_rights.py) · [Run log](checks.txt)

Default mode recalculates all four tables in memory, verifies their stored bytes and deletes scratch copies of the fixture scripts and their products. The optional `--write` flag regenerates only this folder's four audit tables after checks. Preserve the original evidence if a source changes.

The checker joins [registration](../../../registry/projects.csv), [reference cases](../../../registry/cases.csv), [source keys](../../../registry/sources.csv), [assignment records](../../records/learning.csv), [modules](../../modules.csv), [prior replay evidence](../../audit/applied_rebuild.csv) and [decision links](../decisions/cases.csv). It matches the actual assignment bytes to direct local source files. It compares every primary table with the corresponding practice export, selecting the relevant project from shared informatics tables. It checks linked result versions without rerunning every analysis. Failure tests change membership, source routes, denominators, visit times, missing estimates and release periods in memory.

The checks cover individual practice archives and linked tables. They do not grant distribution rights, clear earlier public versions, inspect private identities, audit every mention in every linked work, prove human authorship or replace independent review. No original study, manuscript, access setting or shared register was edited.
