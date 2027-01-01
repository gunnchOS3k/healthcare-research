# Movement tasks · What changes when a reading is missing?

[Blind practice kit](Practice.zip) · [Seven stages per project](lesson.md) · [Scoring lookup](scoring_key.csv) · [Worked answers](answers.md) · [Design](design.md)

Private, AI-assisted exercises on three sets of dimensionless synthetic scripts. Extract Practice.zip in a fresh folder and start with START_HERE.md. Its three signal files use reordered opaque IDs. The separate lookup matches project plus trace to the original ID, group, truth and length. Save predictions before opening that lookup or the results. No participant, clinical outcome or real control is involved.

## 79 · WR-02 · The timestamps can decide the answer

[Frequency plots](results/frequencies.svg) · [54 decisions](results/WR-02.csv) · [2,160 candidate sets](results/candidates.csv)

Retain 32 readings in four seconds and shift odd readings one original 80 Hz tick later. Using actual times recovers all 40 scripts uniquely within 0.25 Hz. Assign those same values their nominal times and all 40 have tied maximum projections. A different pattern that shifts just one in four readings gives 32 **unique but wrong** results. The highest peak alone cannot settle the question.

| Eight nominal readings per second, no additional gap | Correct single maximum | Wrong single maximum | Tied maximum | Correct if smallest peak always chosen |
|---|---:|---:|---:|---:|
| Regular | 0 | 0 | 40 | 8 |
| Odd positions shifted, regular times assumed | 0 | 0 | 40 | 8 |
| Odd positions shifted, actual times | 40 | 0 | 0 | 40 |
| One in four shifted, actual times | 8 | 32 | 0 | 8 |

![Candidate frequencies at nominal 8 Hz for the three actual sample grids](results/frequencies.svg)

**Interpretation guide.** The first four columns specify nominal rate, timing pattern, loss mask and clock used for analysis. A tie receives no unique recovery credit. For example, a 3 Hz script under regular sampling produces tied maxima at 3, 5, 11, 13 and 19 Hz. The extension searches through 19.75 Hz deliberately. The [original pilot](../../movement/protocol.md) searched only below half the nominal rate. Their denominators match but their decisions differ. The code reduces angles modulo a full cycle before projection to preserve conjugate aliases. No filtering or interpolation is assumed. A favorable exact timing pattern on these scripted waves cannot establish bandwidth, recovery of arbitrary signals or the meaning of a movement.

## 80 · WR-03 · Two identical wrong counts

[Repeatability protocol](protocol.md) · [72 decisions](results/WR-03.csv) · [4,320 paired replays](results/repeats.csv)

Under usual pace, full amplitude and two lost readings per ten, treating gaps as breaks produces identical counts on 57 of 60 scripts. None has the correct count in both views. Joining high runs only across short marked missing intervals restores both counts on all 60. At 65% gain that same bridge succeeds on just 52 scripts, including 27 of 30 complete and 25 of 30 omitted scripts.

The first four controls give scripted pace, gain percent, missing positions in each ten and counting rule. Identical includes equal wrong counts. False means a complete script called omitted and missed means an omitted script called complete. Counts outside nine or ten are unresolved. A different phase of missing readings on one stored trace is a repeat analysis, without evidence from a separate acquisition.

## 81 · WR-04 · Which confirmations cost extra idle activations?

[Local prototype](prototype.html) · [60 command error matrices](results/WR-04.csv) · [7,200 decisions](results/attempts.csv)

At the smaller amplitude, threshold 0.45 and 500 ms response window, adding a three-sample hold as an alternative to a second rise captures eleven more intended commands. It also adds **16 idle activations**. Choosing the five-sample alternative captures five more intended commands with the same idle activation count in these fixtures.

| Confirmation | Intended activated | Intended missed | Idle activated | Idle clear | Successful intended latency | Intended high samples / rises |
|---|---:|---:|---:|---:|---:|---:|
| Second rise | 40 | 20 | 7 | 53 | 492.5 ms | 248 / 102 |
| Second rise or hold 3 | 51 | 9 | 23 | 37 | 164.7 ms | 166 / 70 |
| Second rise or hold 5 | 45 | 15 | 7 | 53 | 400 ms | 229 / 93 |

The first four controls give amplitude, threshold, deadline after first high and method. Each row has 60 intended and 60 idle windows. High samples and new high runs include unsuccessful intended traces. They are exposure counts. They cannot measure comfort, required effort or preference. Mean latency excludes misses and changes its denominator across methods. A value of −1 means no successful intended trace.

Open prototype.html locally. Choose a method and step through readings with the keyboard or buttons. A clock step advances only on input. Cancel or reset at any time. The separate button-only rehearsal allows explicit confirmation with no deadline. It has no measured performance. The page loads no external resources and sends no actual command. The tests check the state logic and sampled button transitions. Visual rendering, assistive technology behavior and accessibility for real users still require independent evaluation.

## Verification and continuation

Use standard Python 3.9 or newer in this folder. Node is needed for the independent prototype replay. If it is unavailable that one test is reported as skipped. Use a new output folder for a manual replay. The practice builder writes a new kit and scoring key only when those names are unused.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [local freeze](frozen.txt) and [hashes](inputs.sha256) record this design after inspection of pilot materials. All [six original comparisons](results/controls.csv) agree across 2,676 rows. The [saved checks](checks.txt) independently reconstruct all projections, pulse counts and command outcomes. They also replay the prototype on all 7,200 attempts, check blinded input preservation and compare regenerated files byte for byte.

[C02](../dossiers/C02.md) requires independently justified signal and timing assumptions. [C03](../dossiers/C03.md) requires unseen scripts with independently established labels. [C04](../dossiers/C04.md) requires approved task design, accessibility review and user evidence. Human verification, novel evidence and permission for any real setting remain open. No clinical conclusion, device performance, therapy evaluation or actual accessibility claim follows from the exercise.
