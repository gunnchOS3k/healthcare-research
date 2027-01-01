# C04 • What happens when a confirmation gets no response?

**[Expanded screen of all 43 results](expanded.md)** found 31 retractions, one corrected review and 11 records with no linked notice returned. Two additional primary studies inform how to measure confirmation and unintended activation. [All decisions](review.tsv)

**Keep the 12 retracted results out of the evidence set.** Their links match the official notice in both directions. Three separate primary studies provide examples of confirmation, cancellation and how intent was checked. None supplies the missing WR-04 response probabilities. [Source checks and exclusions](sources.md) · [Audit plan](design.md) · [Reconstruction](comparators.tsv) · [Default comparison](defaults.tsv)

## A narrower decision for WR-04

The [earlier review](../reading_c04/README.md) counted automatic commands, prompts and misses. Here the same 0.45 threshold and 500 ms window are held constant. Compare two possible interpretations of **silence** after a prompt. This is a count of possible responses on fictional scripts. No command is sent or proposed for real equipment.

| Script range | Intended and idle prompts | Minimum approvals if silence withholds | Minimum cancellations if silence proceeds | Maximum mistaken cancellations of intended prompts |
|---|---:|---:|---:|---:|
| Full | 27 and 39 | 17 | 33 | 10 |
| Smaller | 27 and 40 | 19 | 33 | 8 |

The calculation uses [transfer rows 26–33](../reading_c04/results/transfer.csv), support1 against either5, with 60 intended and 60 idle scripts per range. Leave automatic and blocked outcomes fixed. Count at most one deliberate action per prompt. The minimum assumes perfect placement and no other action cost. **No responses were observed.**

**Check the smaller range.** The target is at least 45 intended commands and at most seven idle executions. The automatic stage supplies 26 and zero. If silence withholds, at least 45 − 26 = 19 approvals are needed and at most seven idle prompts may be approved. If silence proceeds, at least 40 − 7 = 33 idle prompts require cancellation. Canceling more than eight intended prompts would reduce 26 + 27 below the target. With complete nonresponse the two rules yield 26 intended and zero idle versus 53 intended and 40 idle. A smaller action count cannot establish acceptable performance.

**What if the mix changes?** Holding conditional script frequencies fixed, let p be the intended share of all windows. In the smaller range the two idealized action requirements per window are 19p/60 and 33(1−p)/60. They meet at p = 33/52, about 63.46%. The full-range crossover is 33/50 or 66%. These are reweighted counts under rate-equivalent targets, with no estimate of real command prevalence or effort per response. Never interpret them as events per hour or as a reason to enable execution on silence.

## Why the public results cannot set that default

* A [gaze plus key experiment](https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2024.1365838/full) reports 22 and 60 failed tasks out of 1,600 each. The extra 38 failures amount to **2.375 percentage points**. Even if each failed task could contain only one first wrong trigger and all wrong triggers counted as failures, the change could range from −22/1,600 to +60/1,600, or **−1.375 to +3.75 points**. A failure can include a timeout. Both tasks require a key press.
* A [wink cancellation experiment](https://www.frontiersin.org/journals/neurorobotics/articles/10.3389/fnbot.2020.583641/full) measures detection under cues. A false wink can cancel a wanted command. An erroneous affirmative response can execute an unwanted one. Those events have opposite consequences. One printed detection rate does not reconcile with the nominal trial count.
* In a [single-switch scanning study](https://pmc.ncbi.nlm.nih.gov/articles/PMC3975284/), the same 901 false activations equal **7.24% of 12,440 nonintentional opportunities** or **27.31% of 3,299 activations**. This pooled arithmetic shows why the intended denominator matters. Neither rate describes a response to an idle WR-04 prompt.

**What to measure next.** A future authorized evaluation would need an independent record of intent, prompt availability, deliberate choice, silence or timeout, final execution and correction. Separate intentional wrong-target choices from accidental activations and count blocked attempts. Retain a reachable alternative input path. Human review, ethics, accessibility, acceptability and any safety assessment remain open.

## Offline check

Run from this directory in the original private tree with Python 3.9 or later. [Recorded checks](checks.txt) cover the [screen](screen.tsv), exact integer bounds, cue denominators, mirrored defaults and byte reconstruction. The frozen files are local evidence of what was inspected. The checks cannot refresh external publication status.

```sh
shasum -a 256 -c sources.sha256
shasum -a 256 -c expanded.sha256
python3 -B audit_c04.py
python3 -B expand.py
python3 -B -m unittest discover -v
```

To regenerate only the three output tables in a private working copy, use `python3 -B audit_c04.py --save`.
