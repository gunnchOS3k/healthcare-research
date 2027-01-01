# B03 · Can eight correct readings still give a misleading mean?

[Design](design.md) · [reading and numeric audit](sources.md) · [venue checks](routes.md) · [tests](checks.txt) · [prior receiving study](../signal_gaps/README.md)

**Yes, on these fictional records.** Delete the two smallest values in each ten-slot minute. Every retained value agrees with its source, yet the eight-slot mean misses the full mean by more than the illustrative 2.5 degrees per second in all 48 minutes. Deleting the two largest instead leaves all 48 means within that tolerance. Both tests lose 20%. A count establishes how many usable readings arrived. Accuracy of a derived value needs a separate check.

## Decisions at equal loss

[336 comparisons](results/summary.csv) · [3,792 window calculations](results/windows.csv) · [96 paired comparisons](results/paired.csv). For the table, use original order, two slots lost, tolerance 2.5. Every low-loss window is ineligible on error and every high-loss window qualifies. The two relevant conditional rates therefore use different sets of 48 minutes.

| Rule | False releases when lowest values missing | False holds when highest values missing |
|---|---:|---:|
| Count or reconcile at eight | 48/48 · 100% | 0/48 · 0% |
| Strict at eight | 38/48 · 79.17% | 10/48 · 20.83% |
| Reconcile at nine | 0/48 · 0% | 48/48 · 100% |
| Require first slot as well | 0/48 · 0% | 0/48 · 0% |
| Require a visible zero as well | 0/48 · 0% | 0/48 · 0% |

**Why the two apparent fixes fail.** The [generator](../../../projects/HI-03/generate.py) puts zero first and every later value is higher. Requiring the first slot succeeds by taking advantage of this pattern. Rotate values so either extreme pair can occupy the same missing positions, holding the clock and native units fixed. There are five paired locations per minute. The first-slot rule now wrongly releases 192/240 low-pair cases (80%) and wrongly holds 48/240 high-pair cases (20%). The zero rule still separates those cases. Add five to all values and its errors change again. Despite identical mean errors, it now holds all 240 qualifying high-pair cases. Each transformation deliberately exposes a dependency. No repeated location supplies a new independent sample.

The strict rule excludes valid radians and some accepted timing offsets. Its lower release count reflects those exclusions. It cannot see the missing values. At tolerance 1.5 both extreme two-slot losses fail. At 3 both pass. Across the 336 original interior two-slot deletions, all means meet 2.5 and 48 miss 1.5. No threshold here is a device standard or a recommended release rule.

## Check a pair by hand

1. Read device A, minute 1, sequences 0–9 in [clean.csv](../../../projects/HI-03/clean.csv). The ten values sum to 135.9, so the full mean is 13.59 degrees per second. Zero counts.
2. Remove slots 0–1. Subtract 7.1 and divide the remainder by eight. The result is 16.10 and the signed error is +2.51. An eight-slot release is wrong by this exercise's criterion.
3. Instead remove slots 8–9, subtracting 44.2. The remaining mean is 11.4625 and its error is −2.1275. A nine-slot rule would hold an acceptable result.
4. In the summary, a false release rate divides wrong releases by ineligible windows. False holds divide wrong holds by eligible windows. The CSV separately reports wrong releases as a fraction of releases. Blanks denote empty denominators. Explain why a rule that releases nothing can have zero false releases with no estimable error fraction among releases.

## Boundary of the evidence

[Historical checks](results/controls.csv) preserve the original delivered, valid and credited counts across 2,304 device-minute and rule rows and all 144 release summaries. They also reconcile the three agreeing-source rules from the earlier two-slot challenge. This new test supplies agreement on every retained reading and changes the **assessment target** to mean error. All six gates evaluate the same unedited retained mean. For matched rows the unit column records the native source unit. Offset and means are in degrees per second. The offset is imposed after unit conversion.

[Mobley et al.](sources.md) concerns predicting which records are absent. Rebuilding [their printed counts](results/denominators.csv) gives 455/1,495 missing nights, or 30.43%. Hypothetically excluding the 37 participants with no nights recorded yields 270/1,310, or 20.61%. The [classification audit](results/classification.csv) also flags 198 versus 182 forest predictions of absence in different tables. Verify prediction sets before combining. These figures have no role in setting local loss or tolerance.

Keep this analysis separate from [E02](../decisions/questions.csv) on retry budgets and deadlines. There are no transmission attempts, costs, clinical decisions or instrument claims here. HC-01 and HI-05 remain separate, unlinked teaching cases. The two external degradation studies in the [reading record](sources.md) already show that missingness and downstream metrics deserve joint evaluation. A standalone contribution remains unproven. Human reviewers should define an application-specific error target and test unseen series with different shapes, units, offsets and independently known values before considering generalization.

## Rebuild offline

Use standard Python 3 in this folder. Supply a new output directory name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py fresh
diff -r results fresh
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

The [freeze](frozen.txt) followed inspection of the teaching examples and preceded these calculations. Independent tests derive errors from the generator and removed sums, check conditional rates, recover the published intersections and require byte-identical reconstruction. The same assistant implemented both checks. Human reconstruction remains outstanding.
