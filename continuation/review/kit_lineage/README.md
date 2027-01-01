# Does the technical replay use the learner's inputs?

**G7 checks the instructor run.** Every one of the 120 primary comparisons in the study room matches the corresponding recorded output, covering 4,940 data rows. The combined [independent practice archive](../../learning/Independent-practice.zip) reproduces **34 of 38** module input lists exactly when the original code and support files are held fixed. The other four modules require six additional files. Supplying those restores all 38 fingerprints. None of these checks verifies an individual's attempt.

[By project](by_case.tsv) · [By module](by_stage.tsv) · [Five case checks](exceptions.md) · [Numerical results](exceptions.tsv) · [Design](design.md) · [Recorded checks](checks.txt)

## What belongs in each exercise?

For the first 18 studies, the learner receives **28 of the 29** original declared input files byte for byte. Sixteen projects have exactly their original payload. PH-02 adds a replicate file. HA-01 gives a different, rounded day of 45 visits in place of the historical 28. Compare the [single-day exercise](../../operations/HA-01/challenge.md) with the [original](../../../projects/HA-01/challenge.md). The batch generates its demand separately. The same filename alone would be misleading.

Fourteen challenges still begin with the original reference assignment. The guided view in each of those cases shows a stress extension. HF-01, PH-02 and HI-05 use later extension prompts. HA-01 has its own single-day prompt. Of the next 102 projects, 100 use applied challenge prompts and PH-03 and HE-04 ask the learner to code evidence. The [project table](by_case.tsv) records both assignment and comparison. The comparison's file name comes from the G7 record. Source paths are relative to the private repository root. A plus marks two destinations for one file and a vertical bar separates distinct learner entries.

**Suggested teaching order.** Decide whether the goal is the base challenge or an extension before checking totals. For the original OR-01 use 1,023 bookings. To check the later 1,995-booking schedule, use Overflow. To check PH-01 travel timing, use Transit. Save an independent PH-03 coding attempt **before opening Freshness**, whose historical labels match the comparison inputs. The separate workshops pose different questions. A shared input does not make their instructions interchangeable.

## Six files absent from the base archive

| Group | Additional files used in the technical run | Consequence |
|---|---|---|
| [People extensions](../../extensions/people/run.py) | itinerary.csv | PH-01's travel settings depend on a timetable. The separate Transit packet has the identical bytes. |
| [Community](../../community/run.py) | codes.csv | PH-03 uses historical judgments for the saved comparison. The learner's task deliberately calls for new coding. Freshness contains the historical file. |
| [Training](../../training/run.py) | features.csv and rubric.md | HE-04 uses instructor features to score scripts. The rubric is included in the integrity check. Keep original classifications separate until the learner has committed a rating. |
| [Benchmark](../../benchmark/run.py) | Rebuilt HA-01 daily.csv and results.csv | These support a second audit in the same run. HQ-01's primary output comes from its own input.csv. |

The four groups contain 14 project IDs. The missing data do **not** imply 14 incomplete exercises. A group runs several tasks together. The PH-02 calculation below, for example, needs neither historical page codes nor the vehicle file used by a shared validation step. Avoid adding an answer-bearing file to a blind kit merely to make batch execution possible.

## Counting rules and limits

* Compared the combined archive with 120 individual kits at the exact order, ID and filename. All 411 payload files agree, including 171 case files and 240 instruction files. The two archive-level entries are separate. Every challenge starts with the verified local assignment body followed by the reconstruction note heading. The [existing catalog](../../catalog/README.md) documents file schemas.
* Of 171 case entries, 170 have an exact staged destination. HA-01's sample is outside the batch. Counting paths instead of entries, subtract one shared discharge file and one shared tract file, then add the two extra HI-05 destinations used for writer and receiver comparisons. That leaves **170 distinct paths** within the 38 groups. Code, protocols, recorded freezes, schema and other support account for another 131 paths. With four additional local files and two regenerated prerequisites, the total is 307. A file may be staged only for a comparison check, a template or an earlier exercise.
* [The technical replay](../../audit/rebuild_applied.py) fingerprints sorted path and SHA-256 pairs for each batch. This audit reconstructs those fingerprints in memory, replacing each designated source with actual archive bytes. The two regenerated prerequisite hashes are checked against [prior identical outputs](../../audit/applied_files.csv). This procedure verifies the saved dependency manifest. It does not rerun every model or attest to external parser installation, runtime behavior or every file read. No case is assumed self-contained from a stage match.
* Every [G7 technical replay](../../records/acceptance.csv) result is bound to [its primary file](../../audit/applied_rebuild.csv) and the current stored digest. Shared informatics files are split by project before dropping the project column. The study-room check compares ordered CSV cells, independent of quoting and line endings. The [five independent calculations](exceptions.md) cover 126 distinct settings and 726 selected result fields. Other rows receive a provenance check only.
* The scope is the 120 registered cases. Center-wide programs with no project IDs, permissions, real performance, pedagogical sufficiency, blind human reconstruction, independent authorship and publication readiness remain separate.

## Recheck offline

Run in this folder in an intact private tree with Python 3.9 or later. No package installations or network requests are needed.

```sh
shasum -a 256 -c source.sha256
python3 -B lineage.py
python3 -B -m unittest discover -v
```

The default check reconstructs three local tables in memory and compares the saved bytes. To explicitly replace only these tables in a working copy, run `python3 -B lineage.py --save`. The [input record](source.sha256) and [freeze timestamp](frozen.txt) identify the reviewed snapshot. Any subsequent source change requires a new comparison. The live acceptance rows are checked for identity, status and result links so dates and checkpoint changes alone do not break the test.
