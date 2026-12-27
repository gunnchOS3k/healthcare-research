# HI-05 · Can a receiver tell zero from missing?

A fictional logger reports a minute of zero angular speed followed several minutes later by an empty window. Both might appear as “0” in a poorly designed export. Decide whether the receiving analyst can reconstruct the original evidence from a FHIR R4 collection.

**Start in the lab.** Inspect minutes 1, 7 and 10. Compare writer A with B across midnight. Try a wrong unit and then a plausible edit to speed. Explain why the receiver needs a comparison with the source in the second case.

| Task | Material |
| --- | --- |
| Rebuild the mapping | [Seven-part guide](learn.md) and [practice script](starter.py) |
| Start over independently | [Blank assignment](challenge.md) and [worked checks](answers.md) |
| Defend a release decision | [Memo](memo.md) and [B02 working manuscript](B02.md) |
| Inspect the source | [Motion windows](windows.csv) and [session schedule](session.json) |
| Read example messages | [Writer A](results/bundle-A.json) and [writer B](results/bundle-B.json) |
| Audit the results | [Crossed exchanges](results/roundtrip.csv) and [altered collections](results/mutations.csv) |

## Reproduce locally

Use a terminal inside the extracted HI-05 folder. Python 3.9 or later is sufficient. No FHIR server or external package is used. Run [the tests](test_exchange.py) first. Then run [the study](run.py) into a fresh folder.

```sh
python3 -B -m unittest discover -v
python3 run.py --output my-run
```

Omitting the output argument replaces the four files under results/. The test suite regenerates all four elsewhere and compares their bytes. It includes a hand-built fixture with a different time offset. Keep original inputs for the 19 fixed trial types. Use a separate script to experiment with another session.

## Data dictionary

**Input.** windows.csv reproduces the synthetic DH-01 trace byte for byte. No device supplied those values. end_min is a one-based slot number. expected_packets and received_packets count transmissions. mean_abs_gyro_dps is the supplied mean absolute angular speed of one axis, in degrees per second. For this exercise the axis is assigned the label X. Zero is a number. A blank means no speed is available. No raw acceleration or rotation samples are recovered.

**Context.** session.json adds a fictional logger ID, session ID, first slot start, provenance recording time, length and nominal packets per minute. Times are whole seconds. device_id and session_id are local identifiers. The start is January 1 at 23:55 UTC, and slot 12 ends at 00:06:59 UTC on January 2. The generated provenance record is timestamped at 00:07:10 UTC. No person or clinical encounter appears.

**Messages.** Each JSON file contains one collection Bundle with 12 Observations, one Device and a Provenance record. Each slot's two integer packet components use distinct local codes. The speed has UCUM code deg/s. A no-packet slot carries only an unknown result reason in place of the quantity. A partially observed minute keeps its numeric summary. Decisions about excluding that summary belong to the subsequent analysis.

**Clean comparisons.** In roundtrip.csv the first letter of path selects the writer and the second the reader. Writer A uses UTC. Writer B uses an offset of −06:00. minute, expected, received and speed_dps come from decoded fields. state distinguishes missing, zero and positive. start and end retain the original serialized offsets after schedule checks. device is the verified session identity. matched records agreement after normalization.

**Changed collections.** In mutations.csv trial names one intervention, expected specifies the intended result and outcome is the observed result. Match means equivalent recovered fields. Reject means local contract checks stopped the collection. Mismatch means a structurally plausible record differed from the original upon comparison. Each trial begins from an untouched collection.

## Interpretation boundary

The two code paths were developed together for this fixture. They use different traversal and mapping logic, with shared concepts, clock parsing and a common runtime. The checks exercise a narrow local teaching agreement. They cannot certify FHIR conformance, independent vendor support, trace authenticity or clinical usefulness. The addresses under example.org are identifiers only. Do not send these files to a live health information system.
