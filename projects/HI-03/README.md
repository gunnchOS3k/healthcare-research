# HI-03 · Can ten messages hide a missing reading?

A fictional receiver expects ten angular speed readings per minute. A retransmission can fill a missing row without replacing the lost measurement. Determine whether a local alarm identifies the right problem and whether enough independent readings remain to release a summary.

Start with the [seven-step guide](learn.md) and [starter](starter.py). Then work on the [independent task](challenge.md). Save your first attempt before opening the [worked answers](answers.md), [decision memo](memo.md) and [B03 working draft](B03.md).

## Files and assumptions

| File | Interpretation |
| --- | --- |
| [clean.csv](clean.csv) | Four fictional devices A–D. Each has 120 zero-based sequence numbers, acquisition time in milliseconds since start, a nonnegative angular speed and either deg/s or rad/s. Zero is a measurement. |
| [faults.csv](faults.csv) | One row per device and minute. Drift is added milliseconds per sequence step. Gap is the number of leading slots removed. Copy controls a repeat at local slot 7 and unit_edit changes the label at slot 8. |
| [audit.csv](results/audit.csv) | One device-minute per scenario and rule. Truth and alarms list affected categories. Valid counts distinct usable slots. Credited gives the receiver's count. |
| [detection.csv](results/detection.csv) | Window alarms compared with actual faults. TP, FP, FN and TN mean true positive, false positive, false negative and true negative. Blank rates have zero denominators. |
| [quality.csv](results/quality.csv) | Release and hold decisions at thresholds of eight, nine or ten slots. Usable means the source qualifies. Released means the receiver passes it. |

A scenario name lists enabled mechanisms. For example, gap+copy applies just those columns. All scenarios start with the same clean rows. This is an upstream exercise in deciding what counts toward a minute. The HI-05 exchange and DH-01 review studies have separate synthetic inputs and different sampling assumptions.

## Reproduce locally

In Terminal, open this folder and run these commands with Python 3.9 or newer. The analysis uses only the standard library. The first command checks the saved results. The others also regenerate separate input copies and analyze those.

```sh
python3 -B -m unittest discover -v
python3 -B generate.py --output practice-inputs
python3 -B run.py --input practice-inputs --output practice-results
```

[generate.py](generate.py) uses seed 20303 and a fixed intervention schedule. [run.py](run.py) defaults to the supplied CSVs and writes into results unless given an alternate directory. [Tests](test_quality.py) exercise timing boundaries, equal and conflicting repeats, ambiguous labels, empty minutes and byte reproduction.

None of the thresholds establishes a device specification. The model checks reading eligibility without estimating an aggregate from mixed units. A downstream analyst would first verify the source unit and convert values to a common scale.
