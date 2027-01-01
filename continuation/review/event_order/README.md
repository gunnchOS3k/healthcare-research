# PE-02 and HI-04 • Timing and attribution

Private exploratory controls • 1 January 2027 UTC • AI-assisted, pending independent human reconstruction. The exercises use different fictional inputs. PE-02 has a simulated day clock. HI-04 has three undated language fields. No form was joined to a queue record or given an invented timestamp.

## PE-02 • Does less waiting mean leaving earlier?

**With two reviewers and no duplicate registration, spreading appointments reduces average queue time by 12.9725 minutes but moves average exit 14.0275 minutes later.** This one-change comparison keeps the same 3,600 fictional requests, work, arrival deviations and ascending ID rule. The mean exit moves later on all 60 matched days. No inference about travel, preparation effort, convenience or satisfaction follows.

| [PE controls](results/pe.csv) | Clustered | Spaced | Change |
| --- | ---: | ---: | ---: |
| Average queue minutes | 35.400833 | 22.428333 | −12.972500 |
| Average minutes from arrival through exit | 57.336389 | 44.363889 | −12.972500 |
| Average exit minute from the common day origin | 222.389167 | 236.416667 | +14.027500 |

Use reviewers = 2, duplicate = 0, tie_policy = ascending and compare spaced = 0 with 1. Each block of ten arrivals moves by 0, 6, …, 54 minutes. Their mean shift is 27 minutes. For every matched day and numeric ID the change in exit minute equals the change in arrival minute plus the change in queue time plus the change in required activity. The eight-minute form stays in the activity term for repeat visits. Only duplicate registration work can be removed.

* Of 3,600 visits, 2,540 exit later, 1,002 earlier and 58 at the same minute. In 1,642 cases a shorter queue coincides with a later exit. Moving an appointment later is not itself an additional queue wait.
* Reversing equal-time ID priority at both stages changes 2,146 individual queue values in the spaced arm. The mean exit difference remains positive at 14.135556 minutes. In the no-duplicate comparison, returns-first and fresh-first match ascending ID because nobody rejoins the desk. With duplicate work and clustered arrivals, changing only that desk tie rule affects 97 waits for returns-first and 866 for fresh-first versus ascending ID.
* Against the older clustered **duplicate-entry** baseline, the spaced no-duplicate plan instead moves mean exit 16.195556 minutes earlier. This second comparison changes two controls. Its mean shift is +7.243506 minutes in the single-entry group and −40.918950 in the repeat group. The earlier study's 207 longer waits refer to that two-change comparison.

The [full table](results/pe_detail.csv) uses base columns for the historical baseline at matched staff and tie policy. Spacing columns isolate the spacing change at matched duplicate policy, staff and ties. Group p95 columns average the daily nearest-rank group percentiles. The [day table](results/pe_days.csv) shows the primary contrast under each tie convention. Mean times and matched differences use full precision before display.

## HI-04 • Can a message overwrite a correction?

[The four scripts](../../informatics/HI-04/inputs/forms.csv) supply intake I, desk D and confirmed C language. No sequence numbers, arrival timestamps or clinician observations are provided. The [form comparison](results/hi.csv) asks which conclusions survive alternative delivery orders. The unrestricted case admits six permutations per visit and 1,296 combinations across four visits. The order constraints in other rows are hypothetical. Counts of combinations imply no likelihoods.

| All possible orders, intact visit labels | Script matches out of four | Discrepant releases | Missing final values | Policy holds |
| --- | ---: | ---: | ---: | ---: |
| Last message | 2–4 | 0–1 | 0–1 | 0 |
| Last nonempty message | 3–4 | 0–1 | 0 | 0 |
| Confirmed source takes precedence | 4 | 0 | 0 | 0 |
| Hold conflicting nonempty values | 3 | 0 | 0 | 1 |
| Require timestamp evidence | 0 | 0 | 0 | 4 |

For order_evidence = all and masked_visit = 0, changing rule from last to confirmed changes min_matches from 2 to 4. Two order-sensitive visits become zero. **This is circular agreement with the scripted reference.** It cannot validate accuracy. Last delivery can overwrite v2 with the conflicting desk value or erase v4 with a late blank. Ignoring blanks solves only the latter. Under rule = last, changing only order_evidence from all to confirmation_last also makes the minimum four. No such delivery guarantee is documented.

A second one-control comparison keeps order_evidence = all and rule = confirmed. Masking the confirmation's visit label changes attribution holds from zero to two. Both v1 and v3 have intake ID sim-a and identical language values. The hypothetical ID-only fallback cannot show which visit owns either confirmation. It holds both, even when values agree. Only a unique retained ID permits fallback in this test. No personal information or new confirmation was obtained.

[Per-visit order outcomes](results/hi_orders.csv) separate attribution holds, policy holds, blanks, mismatches and matches. The minimum and maximum witnesses specify the delivery order separately for each visit. A minimum match count is the number matching in all their admissible orders. A maximum is the count matching in at least one. These extrema are attainable because orders can be chosen independently across scripts.

## Verification and holds

The [design](design.md) and [input digests](inputs.sha256) preceded these calculations. Default checks below use Python 3.10+ and standard library only.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B run.py
python3 -B independent.py
python3 -B -m unittest discover -v
```

The [queue implementation](journey.py) matches eight prior summaries, 480 day rows and 480 first-day timelines. The [form analysis](forms.py) matches 16 historical trials. Both check the lab copies. A [separate replay](independent.py) dispatches each minute in the two main PE arms and enumerates all 14,090 HI order assignments across 40 settings, counting repeated orders under different policies separately. [Eight tests](test_event_order.py) include a fresh temporary-folder byte comparison. Two hand-test expectations were corrected after comparing with the input and independent calculation. Day-one request 4 waits four minutes under spacing, and total order assignments include both the first and last confirmation constraints. No generated tables changed. [Verification log](verification.txt) records final checks.

A separate retained run can be made with `python3 -B run.py --new repeat`. See the [lesson](lesson.md) and [answer key](key.md). No manuscript text was changed. The [G06](../dossiers/G06.md), [F02](../dossiers/F02.md) and [G19](../dossiers/G19.md) reviews still need human assessment of measurement, timing, attribution and overlap. Actual event provenance, verified encounter linkage, cost, patient burden and independent outcome evidence remain unavailable.
