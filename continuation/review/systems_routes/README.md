# Which files could a reviewer actually use?

**Private technical check · 1 January 2027 UTC · hold both routes.** The [publisher evidence](sources.md) recovers Health Systems research article requirements and double-anonymized review from an indexed official title page. The separate Journal of Simulation model assessment is optional. A file set can regenerate every number in a table while still exposing identities or leaving first authorship of the text unresolved.

[Route decisions](routes.tsv) · [Historical document checks](documents.tsv) · [Replayed files](replay.tsv) · [Separate project results](projects.tsv) · [Design](design.md)

## What changed from the primary-only review?

All 50 [candidate records](../venue_status.csv) were checked in both positions. The [earlier screen](../policy_systems/README.md) covered 15 primary choices. Seven of those carry the other journal as alternate. Six more have only an alternate here, adding A06, B05, F02, G16 and G18 for Health Systems and G20 for Journal of Simulation. This yields **28 placements for 21 distinct candidates**. No route was changed.

| Title | Primary | Alternate | Historical teaching drafts | Component only | No text in roster |
|---|---:|---:|---:|---:|---:|
| Health Systems | 12 | 8 | 7 | 0 | 13 |
| Journal of Simulation | 3 | 5 | 4 | 1 | 3 |

The four JOS drafts also have an HS route. The unique record count is seven teaching drafts, one checklist companion and 13 without text. The [human questions](questions.tsv) refer to later technical comparisons. They ask what each outlet would need to evaluate. They do not assign an editor or establish scope acceptance.

## Two different checks on the same historical files

**Can the old file serve as a reviewer copy?** Each of the seven HS-linked teaching drafts carries both proposed names on line 3, lacks a keyword marker and lacks the exact ordered five-part abstract structure. G13 counts 211 whitespace tokens, or 207 after removing four bold labels, against the listed 200 words. The others range from 108 to 187 including labels. Each file has one or two Markdown tables and no inline images. These are structural signals. They do not grade content, count supplements or resolve publisher word-count conventions. No HS requirements were applied to QI01, the G20 companion.

**Can a reader regenerate the historical tables without receiving answers?** All 54 distinct relative targets across the eight files resolve within their respective frozen folders. Only 25 of 37 result files are directly linked. Removing every answer table, document, generator and test still leaves sufficient direct program and raw-input links in six teaching drafts plus the companion. Those seven runs matched **34 of 34** frozen results. HA-01 generates its own visits. The similar learner filename is unsuitable as an assumed external input.

**G05 is the exception.** The disclosure on [line 93](../../../projects/OR-01/G05.md#L93) describes a folder, with zero direct relative file links. A links-only reader lacks both [the entry point](../../../projects/OR-01/run.py) and [the original booking file](../../../projects/OR-01/cases.csv). Using those two existing files in an empty folder recovered all three tables. This is a discoverability issue. No original data were missing from the folder. For JOS specifically, A02, G01 and G03 regenerate 17 tables from direct links, G05 adds three by folder lookup. QI01 adds five separate checklist tables and cannot stand in for G20's joint comparison.

No document has a dedicated heading containing “availability”. Several have mixed reproduction and disclosure sections. Relative links here do not establish that a remote reviewer could open them or that a full statement would meet the applicable data policy. Names in the [prior version record](../../records/prior_versions.csv), distinctive project folders and public history need human review before any attempt to separate reviewer material. A private path is not a permission grant.

## Keep original and later evidence separate

The [registry](../../../registry/manuscripts.csv) contains 78 project links for these 21 candidates, covering 62 different projects. The separate local result check matches [prior rebuild receipts](../../audit/applied_rebuild.csv) for 10 reference extensions and 52 applied pilots. The 2,536 selected rows are a file inventory across unlike outcomes. They cannot be pooled. The initial check exposed two shared-table filters. HI-02 contributes 11 of 51 trial rows to G18. HI-04 contributes 16 of 21 audit rows to the F02 and G06 links. Each file hash covers the full table. PH-03 in G16 has a public directory source basis and needs a specific rights check. Synthetic labels elsewhere do not certify every source for redistribution.

The registry designates possible contributing projects. Their current results need not have been used together or in the historical text. The local Python check reruns only the eight historical studies. A later study, a replay of the same implementation and a human independent reconstruction are separate evidence.

## Run and interpret

From this folder run `python3 -B -m unittest discover -v` for the seven checks, including fresh isolated executions, or `python3 -B preflight.py` for a byte comparison alone with the same executions. Standard library only, checked on CPython 3.14.7. Each execution uses a fresh temporary directory here and verified bytes. The default checks never replace saved tables. An exact difference requires inspection, including possible interpreter effects. The one-time creation option refuses to overwrite existing tables. Local project result and later reading paths are relative to continuation. Original study paths are relative to its parent.

The [AI register](../AI_use.csv) has new use across all 21 and inherited use for the eight records with text. AI markers in those eight cannot resolve who originated a section. Preserve them as history. Before considering reuse, humans must reconstruct provenance, resolve publisher eligibility, independently check methods and sources, assess rights and approve the exact work and authorship. OpenAI Codex GPT-6 assisted this policy lookup and local technical audit. No manuscript, letter, disclosure, author decision, package submission or public action was performed.
