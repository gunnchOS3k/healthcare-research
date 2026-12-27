# SC-01 · Medical supply inventory optimization

Which reorder point minimizes holding cost while maintaining a target fill rate? This exercise models one generic supply over 60 days with a fixed purchase budget, two sourcing choices and variable deliveries. **Every input is invented.** The example cannot determine safe stock levels or support clinical purchasing.

At a $12,000 purchase cap and a 98% pooled fill requirement, a split order policy at **90 units** minimizes mean holding cost under independent delays. Under shared delays the answer shifts to **110 units**. At that same budget, the policy with the lowest holding cost under shared delays averages more shortage days than its single-source alternative.

Start with the [decision memo](memo.md) and [working manuscript](G01.md). The [seven-step guide](learn.md) uses [starter.py](starter.py) to rebuild the model. For an independent attempt use the [brief](challenge.md) and [inputs](inputs.json) alone. Compare with the [worked key](answers.md) afterward.

## Run and verify

Open Terminal in SC-01. Use Python 3.9 or newer with the standard library. No network or installation of packages is required.

```sh
python3 -B run.py --output my-results
python3 -B -m unittest discover -v
```

[run.py](run.py) defaults to inputs.json and writes to results unless an alternate output is provided. For an experiment, duplicate the input as trial.json, change one parameter, and run `python3 -B run.py --input trial.json --output variant`. Preserve the original file. The [tests](test_inventory.py) check hand scenarios, budget enforcement, matched paths, conservation, comparisons and byte reproduction.

## How to read the files

| File | What one row represents |
| --- | --- |
| [inputs.json](inputs.json) | One complete set of teaching assumptions including the seed, costs, horizons and grid. |
| [ledger.csv](results/ledger.csv) | One day of run 1 at $12,000 and point 70. Four source and delay combinations make 240 rows. |
| [trials.csv](results/trials.csv) | One simulated path under one policy, 6,000 rows. |
| [policies.csv](results/policies.csv) | One budget, delay pattern, point and source combination summarized across 100 matched paths, 60 rows. |
| [paired.csv](results/paired.csv) | One split-minus-single comparison of shortage days at the same budget, delay pattern and reorder point, 30 rows. |
| [decisions.csv](results/decisions.csv) | One budget, delay pattern and pooled fill constraint, 18 rows. The two winners can differ. |

A point is the end-of-day trigger measured in units on hand plus units still due. A split purchase requests half a 40-unit lot from each supplier. The purchase budget covers committed orders only. Holding cost is reported separately for closing stock, and unmet units are lost. Fill uses units served over total demand across all runs. A shortage day is any day with unmet demand. These are separate measures of performance.
