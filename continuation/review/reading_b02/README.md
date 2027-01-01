# Which source did the receiver match?

**Private B02 technical decision • 1 January 2027 UTC.** Compare the whole returned set to the source version designated at export. If that version is unknown, leave agreement undecided. A corrected current file can reject a faithful historical return and clear an altered one.

[Reading and search](sources.md) · [Journal routes and holds](routes.md) · [Design](design.md) · [Changed values with exact source lines and wire paths](results/substitutions.csv) · [Revision decisions](results/summary.csv)

## What happened to the nine substitutions?

The [dossier](../dossiers/B02.md) predates the [source comparison](../source_match/README.md) and [isolated receiver trial](../receiver_trial/README.md). Those later checks had already identified the discrepancies. A separate extraction here confirms the historical comparison at the mapped-field level.

- The [guard history](../guard12/README.md) records 13 earlier disagreements. The [prior receiver check](../exchange/README.md) also found lost comparison signs. Passing these examples cannot validate arbitrary messages.
- Of [102 requests](results/inventory.csv), 78 were held, including two lexical probes. These have no field comparison. Of 24 admitted requests, 15 agree and nine differ. The independent extraction reproduces the earlier ledger on **732 of 732 comparisons**, including all 12 differences. That counts agreement between audits. Only 720 of 732 source and return values are equal.
- **HI-05 accounts for six calls and eight changed values.** Three minute-2 changes each recur under two writer layouts. The other three calls and four values are separate HI-02 visit controls. Consequently there are six distinct changed payloads across the two schemas. The source files identify each historical discrepancy. An outside record would still be needed to identify an authoritative version in a changing system.

### Why single totals are misleading

| Original or changed minute 2 | Packets across all windows | Known windows | Sum of window speeds | Mean of known windows, deg/s |
|---|---:|---:|---:|---:|
| 59 packets and 14.2 deg/s | 625 | 11 | 106.4 | 9.67 |
| 59 and 14.3 | 625 | 11 | 106.5 | 9.68 |
| 58 and 14.2 | 624 | 11 | 106.4 | 9.67 |
| 0 and unknown | 566 | 10 | 92.2 | 9.22 |

Both layouts give these [motion results](results/motion.csv). Each has 720 scheduled packets. Speeds are means per minute and receive equal weight among known windows. Recorded zero counts as known. Dividing the original sum by all 12 scheduled windows gives 8.87. Dividing by the nine positive windows gives 11.82. They answer different questions. All displayed means use decimal rounding to nearest hundredth with ties to even.

The [visit controls](results/visits.csv) all total 51 minutes. Minutes linked to IDs flagged active rise from 21 to 51 when one flag changes and fall to one after relinking a visit. Moving both endpoints of v2 forward 60 seconds preserves both minute totals. The epoch values mark absolute UTC seconds. The example interprets a Boolean for a record join only.

[Original path checks](results/controls.csv) reconcile the 48 baseline rows as four paths through the same twelve windows. Each path also has 19 original edits, with two equivalent returns, two altered returns and 15 rejects. The 76 mutation rows, 102 later requests and 732 cells have different units and overlapping origins. [Numerical references](results/numbers.csv) recheck 36 original table comparisons, 17 printed number locations and one repeated abstract locator. None is a new sample.

## When the source changes

The [new comparison](results/revisions.csv) uses four possible complete source versions per schema. For the sensitivity only, imagine that each single change above also exists as its own alternative source revision. [Historical links](results/catalog_link.csv) show how every one of the nine changes could then match some other version. The alternatives are invented, with no claim that the original files were ever revised.

Take a returned minute with **58 packets and 14.3 deg/s**. One alternative contains 58 with 14.2. A different alternative contains 59 with 14.3. Each field separately occurs in the catalog. No whole row does. With visits the edits affect different rows, so even checking each entire row against some version admits combinations absent from every complete snapshot.

| When current and export differ | Motion, false agreements / 48 different returns | Visits, false agreements / 84 different returns | False disagreements among 12 faithful returns per schema |
|---|---:|---:|---:|
| Require the current version | 12 | 12 | 12 each |
| Allow any one whole version | 36 | 36 | 0 |
| Allow a different version per row | 36 | 84 | 0 |
| Allow a different version per field | 48 | 84 | 0 |

Each column counts combinations, never a probability. Motion has five possible returns and visits have eight. Crossing each with four export choices and three different current versions gives 60 and 96 comparisons. The other 52 cases keep current and export equal. The current rule makes no errors there. Across both settings one new motion combination passes field checks alone. Four new visit combinations pass row and field checks. Each combination repeats under 16 version pairs. The export comparison defines truth by construction. Real revision identification remains untested.

## Try it before checking the answer

Start from [line 3 of the original windows](../../../projects/HI-05/windows.csv). Keep the frozen source at export. Suppose the only new current version corrects the count to 58. First score the historical 59-packet return and then a 58-packet return with unchanged speed. Can an export ID inferred from matching contents distinguish an edit from a faithful return?

**Answer.** The first is faithful but differs from current. The second matches current and differs from export. Reversing the export identity reverses the answer without changing either candidate. An authentic export record must come from outside that comparison. A useful next independent challenge would supply blinded export logs and legitimate delayed corrections, then withhold some logs and measure undecidable cases separately.

## Reproduce offline

Run from this directory with the surrounding private tree intact and a new local destination.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py replayed
diff -r results replayed
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

[Seven checks](checks.txt) include an independent enumeration of the 208 decisions, direct source line and payload locations, missing identifiers, broken link controls and byte reproduction. The historical object generator is shared. The subprocess reconstructs 100 ordinary requests locally. The new reader uses the archived disposition to select returns and reconstructs values from input bundles. It never executes a prior decoder or observes a new receiver output. It cross-checks against that earlier output's field ledger. JSON construction already occurred before this pass. Lexical behavior, unknown extensions, provenance authenticity, profile validation, independently maintained systems, clinical utility, external compatibility, novelty and human approval remain open. See [earlier checklist limits](../field_review/README.md) and [human decisions](routes.md).
