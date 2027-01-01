# G06 • A faster visit can still mean a longer wait

Private record • 1 January 2027 UTC • AI-assisted technical exercise

**Exclude PMID 36821535.** The [publisher’s 27 August 2026 retraction](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0357078) follows the August correction. The [source record](sources.md) links both notices, screens all nine search results, distinguishes article access from data rights, and records both journal holds.

[Screen](screen.csv) · [Aggregate discrepancy](denominators.md) · [Pre-run design](design.md) · [Exercise](exercise.md) · [Key](key.md) · [All bounds](results/bounds.csv)

## Which redesign wins in the fictional case?

Compare **removing repeat registration only** with **spacing appointments only**. Both start from clustered appointments with a second desk stop for visits needing an extra form. Removing the stop leaves the eight-minute form intact. All changes below are removal minus spacing. Negative means less time or fewer flagged visits under removal. Each comparison reuses the same 3,600 requests across 60 complete days.

| Reviewers | Group | Visits | Mean elapsed change, min | Mean queue change, min | Longer queue under removal | Net change above 60 queue min |
|---|---|---:|---:|---:|---:|---:|
| 2 | All | 3,600 | −14.858 | −12.676 | 1,374 | −751 |
| 2 | No form | 1,848 | +3.377 | +3.377 | 1,035 | +16 |
| 2 | Form | 1,752 | −34.092 | −29.609 | 339 | −767 |
| 3 | All | 3,600 | −29.996 | −27.814 | 757 | −929 |
| 3 | No form | 1,848 | −11.815 | −11.815 | 570 | −114 |
| 3 | Form | 1,752 | −49.174 | −44.691 | 187 | −815 |

At two reviewers the mean favors removal, but a rule requiring no increase in either group's mean queue time would reject that preference. With three reviewers both group means favor removal. These are separate comparisons at fixed capacity. The exercise does not price an additional reviewer. An extra 14.858 minutes of preparation per removal visit would erase the pooled **elapsed** advantage with two reviewers if everything else were unchanged. No preparation time is observed.

## How much can a shorter record tell us?

[Park et al.](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0279641) describe missing operational detail and assigned timing in one outpatient extract. This motivates a test on fictional records only. The [earlier block-clock analysis](../reading_g06/README.md) retained the work durations. The [prior event-order analysis](../event_order/README.md) examined scheduling and absolute exit. This check deliberately hides service durations even when outer timestamps remain exact.

| Two reviewers, both groups | Possible mean queue change, min | Possible net change above 60 queue min |
|---|---:|---:|
| Arrival and exit only | −14.858 to −9.155 | −1,316 to −133 |
| Also review start | −14.858 to −9.313 | −1,138 to −362 |
| Also form indicator | −13.398 to −11.940 | −909 to −596 |
| Also first desk duration | −13.398 to −11.948 | −781 to −726 |
| Also return desk duration | −12.676 | −751 |

**The extra information needed depends on the question.** With the form indicator retained, the no-form mean queue difference is exactly +3.377 minutes. The no-form change above an hour can still range from −52 to +72. Recording the first desk duration fixes that count change at +16. Using elapsed time as if it measured waiting gives +122. Reporting only the pooled result would conceal this group.

## Why the bounds work

For a matched request let A and B be arrival-to-exit minutes for removal and spacing. Let W be work common to both arms, including any form. X is the extra desk work under spacing, zero when no form is required. Queue times are A − W and B − W − X. Their difference is A − B + X. Common work cancels for a difference of times but generally does not cancel when counting threshold crossings.

The checker enumerates integer values allowed by the [original generator](../../queues/generate.py), sharing each visit’s hidden work across alternatives. It excludes negative queue totals. When review start is visible, exit minus that start equals review work. Each row of [bounds.csv](results/bounds.csv) sums separate visit minima and maxima. The limits need not be jointly attainable on shared servers and are not statistical confidence intervals. Hidden group labels preclude subgroup reports. With no arrival or matched key, even this calculation may fail.

In that table, `visible` is cumulative. Group 0 has no form and group 1 has the extra form. `longer` counts visits with strictly more waiting under removal. `long_net` subtracts the two counts strictly above 60. Values marked `exact` use the full fictional clock for evaluation. Values ending in `if_elapsed` show the erroneous proxy. `added_minutes_to_tie` concerns a uniform unobserved burden in the removal arm alone.

## Reproduce and challenge

Run these commands here using standard Python 3.10 or newer.

```sh
shasum -a 256 -c inputs.sha256
python3 -B audit.py
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

[Runner](audit.py) · [Independent minute-by-minute tests](test_journey.py) · [Eight original controls](results/anchors.csv) · [Evidence log](checks.txt). The default command rebuilds six tables in memory and compares exact bytes. The optional `--write` mode requires a new results directory. During initial checks an exact string comparison rejected trailing-zero formatting differences (15.107500 versus 15.1075). The check now compares numeric values at six decimals. No prior output changed.

The [original requests](../../queues/PE-02/inputs/requests.csv) support matched visit comparisons. Repeated registration within a visit does not establish a person's subsequent attendance. Days are simulated, group membership is constructed and no participant experience, satisfaction, staff cost or clinical benefit was measured. No joining to separate surveys, appointment logs or undated forms. Human verification of the event definitions, missingness process, source permissions, external validity and comparison with other proposed studies remains open. Neither journal has been cleared.
