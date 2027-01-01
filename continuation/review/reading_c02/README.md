# C02 • Eight timing changes, two ways to select a peak

[Try the two-signal exercise](learn.md) · [Answer key](answers.md) · [Design](design.md) · [Prior research](sources.md) · [Publisher checks](routes.md)

**Main finding.** The [earlier sparse schedule](../movement_tasks/README.md) recovered 8 of 40 synthetic frequencies with its original peak score. Keeping the exact samples and fitting a sinusoid with an offset recovered 37. Moving eight readings in a different pattern, still by just one tick each, brought the fitted result to 40. This last figure depends on the timestamps. Recording only half of those displacements brought it down to 16.

The choice depends on what is being protected. At an added RMS disturbance budget of 0.05, the original sparse schedule retained **17** estimates under the separation rule, compared with **14** for the selected schedule. The remaining estimates were withheld. The stronger unguarded result does not establish better stability.

## What changed

Each of the 40 original four-second arrays contains 320 fictional readings at 80 Hz. They cover five programmed frequencies and eight phases. No additional signals, people or devices. The [original pilot](../../movement/results/WR-02.csv) used a narrower search band. The [later timing comparison](../movement_tasks/design.md) used a common 0.25 to 19.75 Hz search in 0.25 Hz steps. Both are reproduced in the [controls](results/controls.csv). The new comparison uses the later band. Keep unique recoveries, unique errors and ties separate. A hit allows an absolute error up to 0.25 Hz.

The nominal slots are ten original ticks apart. In each group of eight, the old sparse plan moves positions 2 and 6 one tick later, counting positions from zero. Before loading the values, the program scores 56 two-move patterns against five possible loss masks. Its first-ranked choice moves position 0 one tick later and position 1 one tick earlier. All 32 values are retained without loss. The regular and odd-shift references have zero and sixteen moves respectively.

For each nonzero difference d between signed frequency bins, sum the complex unit waves at d/4 Hz over the retained times, square the magnitude and divide by the squared sample count. A value of one indicates exact phase alignment. The worst score over the masks and differences fell from 1 to about 0.94695. This checks timing geometry only. It cannot rank all possible real frequencies, phases or mixtures by recovery.

**Tie sensitivity.** Sixteen plans tied on all three timing criteria. The preselected first plan is retained. An [additional check](sensitivity.md) recorded after the initial comparison tested the [other top schedules](results/tied_schedules.csv) too. With correct times and no loss, all sixteen fitted 40 of 40. Their 0.05 stability counts ranged from 14 to 19. Across the 64 tied-plan and loss-mask combinations the unguarded fits recovered 32 to 40. No best-performing alternate was substituted.

## Compare matched decisions

At exact timings, a fixed eight-move schedule and no missing readings, only the fitting rule changes within each row. Schedules use different subsets of the same stored arrays.

| Schedule | Original peak, correct / wrong / tied | Fitted wave, correct / wrong / tied |
|---|---:|---:|
| Earlier sparse | 8 / 32 / 0 | 37 / 3 / 0 |
| Selected | 12 / 28 / 0 | 40 / 0 / 0 |

The projection uses raw cosine and sine scores after subtracting the observed mean. Fitting a constant jointly with the waveform adjusts for the means, lengths and correlation of those two columns. This is an existing [least-squares method](https://arxiv.org/pdf/0901.2573#page=2). Neither method makes aliases disappear when times are indistinguishable.

* **Loss location.** Drop every fourth scheduled position starting at slot 2. The earlier sparse plan loses every displaced reading and all 40 fits tie. At the same 24 retained readings, the selected plan keeps all eight moves and recovers 40. Drop slot class 0 instead and the selected plan has 35 correct and five wrong. The location matters even when retained counts agree.
* **Clock error.** Keep the selected schedule's observed values unchanged with no loss. Interpreting displacements at zero, half, exact and one-and-a-half times their true size gives 0, 16, 40 and 36 unique correct fits respectively. All 40 tie under the nominal clock. Only 12 agree uniquely across the three nonzero clocks. All 12 are held when also requiring a 0.05 disturbance margin.
* **Agreement can fail.** Under the earlier sparse schedule with slot class 1 lost, 11 fit decisions agree across the three clocks at zero extra budget. One of those 11 is wrong. The denominator remains 40, with 29 holds.

## Why the stability check works

For one clock, let d1 and d2 be the smallest and second-smallest RMS residuals among all 79 candidate fits. The distance to a fixed fitted space changes by at most the RMS size ε of a perturbation to the values. This follows from the triangle inequality, using the old fit as a candidate after the perturbation and then reversing the argument. The best distance can rise by at most ε and any competitor can fall by at most ε. A gap greater than 2ε plus the 1e−9 tie allowance protects the winning bin. The exercise also requires two independent sinusoidal directions. Apply the check separately for each listed clock and require a shared winner.

This is a sufficient condition. A hold does not show an estimate would change. The margin protects the discrete estimate against extra amplitude changes, without covering arbitrary clock error or proving the label correct. The disturbance budget is additional to noise already in the fixture. These are repeated tests of the same on-grid arrays. No population rates, new sensing method, diagnostic claim or hardware validation follow.

## Reproduce the work

Run from this directory with the original private files and standard Python 3.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c supplementary.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
```

[Window rankings](results/window.csv) include 56 options and two controls. [Comparison](results/comparison.csv) has 80 rows keyed by `schedule, loss, clock` with clock expressed as a multiplier of the displacement. [Trace detail](results/traces.csv) adds `trace` for 3,200 decisions. [Stability](results/releases.csv) has 160 rows keyed by `schedule, loss, clocks, extra_rms`. The learner's [practice input](results/practice.csv) omits IDs and labels. The [tests](test_reading_c02.py) reconstruct window scores from pairwise time differences and solve the centered normal equations separately from the orthonormal fit, then check margins, masks, the supplementary cases and regeneration of all seven tables in a temporary folder. See the [test log](verification.txt). To make a second copy, run `python3 -B run_c02.py replay` and `diff -r results replay` in a working copy.

Human review remains open on any engineering contribution, off-grid or mixed signals, independent clock references, unseen data, overlapping projects, rights and accountability. Earlier studies and their results remain intact.
