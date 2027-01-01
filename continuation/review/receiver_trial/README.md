# B02 · Which minute owns this reading?

Private R3 research check, 1 January 2027. Synthetic HI-05 and HI-02 records only. **Two readers can agree with each other and still return records that disagree with the original source.** In 247 of 265 deliberately constructed new messages the readers returned the same changed projection. Eight messages were held and ten were equivalent to source. These are counts in a designed grid. They do not estimate a probability of real-world error.

[Design fixed before execution](design.md) · [Interventions](results/B02.csv) · [Summary](results/summary.csv) · [Changed fields](results/cells.csv) · [Historical replay](results/history.csv) · [Prior work](prior_art.md) · [Venue checks](route.md)

## The smallest practical example

In the source, minutes 2 and 11 each received 59 of 60 packets. Their speeds were 14.2 and 16.4 degrees per second. Exchange only those two speed values. Comparing all speeds or even all complete rows, while ignoring the minute identifiers, gives the same collections as before. Comparing by minute reveals two wrong assignments. Exchange minutes 2 and 3 instead. Their packet counts differ, so a comparison of whole rows now exposes the change. Neither message violates this synthetic receiver's local rules.

|Table controls in B02.csv|Fields changed|All values per column agree|All complete rows agree if IDs are ignored|
|---|---:|---|---|
|speed, A, 2-11|2|Yes|Yes|
|speed, A, 2-3|2|Yes|No|
|payload, A, 2-3|4|Yes|Yes|
|payload, A, 1-10|0|Yes|Yes|
|subject, visits, v1-v2|2|Yes|No|
|payload, visits, v1-v2|8|Yes|Yes|

## What each comparison concealed

|New intervention|Messages|Held|Equivalent|Source differences|Differences missed by comparing columns|Differences missed by comparing complete rows without IDs|
|---|---:|---:|---:|---:|---:|---:|
|Whole motion payload, each writer|66|0|1|65|65|65|
|Speed only, each writer|55|0|1|54|54|11|
|Other controls, each writer|6|3|2|1|0|0|
|Subject only, visits|3|0|1|2|2|0|
|Whole visit payload|3|0|0|3|3|3|
|Other controls, visits|5|2|1|2|1|1|
|All new messages, both encodings included|265|8|10|247|244|156|

A and B encode the **same 12 windows**. Their repeated results are paired engineering checks. The visit exercise uses a different source. Each counter records multiplicities, so the failure cannot be attributed to dropping duplicates. Across the new cases 728 of 9,054 compared cells differed. The [102 historical controls](results/history.csv) reproduced all 78 holds, 15 matches and nine differences at the same 12 previously documented field locations among 732 compared cells. Both readers returned identical typed rows whenever both produced output. The guard and the new receiver assigned identical hold dispositions throughout. All local target classes were recovered.

## How to audit the result

- [Independent extraction](extract.py) accepts one pinned configuration line followed by raw JSON request arrays on standard input. It runs in a separate isolated Python process with no project imports, file reads, labels or reference CSVs. It groups resources, resolves identifiers, checks constrained values and normalizes clocks itself. The [unchanged guard](../guard12/receiver12.py) retains its own Node implementation. Both see the same raw batches, including separate lexical cases.
- [Case construction](batches.py) imports the earlier fixture harness only in a separate process. Its expected projections are discarded. [Fresh interventions](interventions.py) read only the clean messages and session. [Source comparison](source.py) reads the original CSVs after extraction, distinguishing Boolean activity, integer counts, timestamp seconds, decimal speeds, text identifiers, unknowns and missing fields. A missing or extra key stops comparison. An explicit unknown appears as an empty value with type NoneType in the change log.
- In the case files, family, stream and intervention are the controls. Guard and receiver columns classify their respective outputs **after comparison with the source**. A mismatch is a successful decode of changed values. Reader agreement compares their typed projections. A hold has no projection, so agreement and shortcut fields are blank. Class gap marks a target or reader disagreement. Summary counts of false clearance include only changed outputs.
- [Ten checks](checks.log) include a new isolated-value sentinel outside the scored grid, paired arithmetic, manual UTC and activity examples, all previous changed locations, source failures, exact archive contents and byte regeneration. The study operates on the [original R4 4.0.1 teaching profiles](../../informatics/protocol.md). No general conformance validator was run on the new cases.

## Reconstruction

[Input-only kit](results/inputs.zip) · [Seven-stage practice](learn.md) · [Separate answers](answers.md) · [Tests](test_receiver.py)

From this directory, with Python 3.10 or later and Node available on the path, use a new output directory. The recorded run used Python 3.14.7 and Node 24.9.0. No dependencies need downloading.

```sh
shasum -a 256 -c freeze.sha256
python3 -B run.py --output fresh
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
```

## Why the decision remains open

The design shares one specification, prior results and an AI-assisted development context. Both implementations use Python JSON handling at some point. The isolated decoder tests implementation separation only. The source is a fixed reference, not evidence of upstream truth. The small projection omits other FHIR content, validates selected provenance and units as constraints and normalizes numeric and clock representations. A held valid message outside the channel is possible. The adversarial swaps were selected precisely because a comparison that ignores identity may fail. Successful detection by a keyed comparison is expected by construction.

The [novelty screen](prior_art.md) identifies substantial prior work. Retain the hold pending independently selected and adjudicated tasks, broader release-specific profiles, external implementation evidence under separate authority, human reconstruction and authorship review. No workplace, patient, diagnostic or interoperability claim follows from these examples. No external activity was authorized.
