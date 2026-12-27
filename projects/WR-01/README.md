# WR-01 · Will a missing interval hide the motion?

Rotate a synthetic three-axis trace, remove one fifth of its samples and measure how the features change. For the short pulse, 15 of 20 contiguous gaps preserve peak angular speed. The worst gap erases almost 95% of the peak. The [sensor limits card](limits.md) explains why these results cannot validate a real device.

Begin with the [seven-step learning guide](learn.md) and [practice script](starter.py). Explore the [feature notebook](features.ipynb) after recording your predictions. For an independent attempt use the [brief](challenge.md) with the three input files. Then compare your work with the [worked answers](answers.md), [memo](memo.md) and [C01 working manuscript](C01.md).

## File guide

| File | Contents |
| --- | --- |
| [traces.csv](traces.csv) | Three four-second traces. Sample IDs 0–199 are spaced 20 ms apart. ax, ay, az are acceleration without gravity in m/s². wx, wy, wz are angular velocity in degrees per second. |
| [rotations.csv](rotations.csv) | Each row lists a coordinate frame, first affected sample and three matrix rows in order, abc, def and ghi. Earlier points stay in native coordinates. |
| [masks.csv](masks.csv) | Each row gives a loss pattern, seed and space-separated missing sample IDs. Seed zero is intact. Each of 20 other seeds supplies a scattered and contiguous loss condition. |
| [features.csv](results/features.csv) | One row per motion, channel, frame and mask. Includes counts of retained samples and neighboring pairs plus four features in channel units. |
| [comparisons.csv](results/comparisons.csv) | Observed feature, intact native reference and absolute percentage change. |
| [stability.csv](results/stability.csv) | Defined comparisons, median, nearest-rank 90th percentile and maximum absolute percentage change. |

## Reproduce

Open Terminal in this directory. Use Python 3.9 or later. The analysis and tests require only the standard library. The [generator](generate.py) creates independent input copies. The [analysis](run.py) uses this folder and results by default.

```sh
python3 -B -m unittest discover -v
python3 -B generate.py --output practice-inputs
python3 -B run.py --input practice-inputs --output practice-results
```

To explore interactively in an existing Jupyter environment, open features.ipynb from WR-01, select a Python 3 kernel, restart and run all cells. Edit the motion, channel and frame variables and rerun from that cell onward. The notebook reads the local run.py and inputs. Without Jupyter, the commands above produce the full analysis. The [tests](test_features.py) also run the notebook's Python cells.

The generator uses a rotating lever with analytic rates and accelerations. The 50 Hz inputs here are separate from the one-minute telemetry examples in DH-01 and HI-05. Comparing the studies requires checking sampling frequency, axis definition, units and missingness before attempting to combine results.
