# A06 · A faster training schedule can still launch later

[Decision table](results/summary.csv) · [Weekly trace](results/trace.csv) · [Worked cases](results/comparisons.csv) · [Evidence](sources.md) · [Design](design.md) · [Venue requirements](routes.md)

**The two-week advantage disappears when the same night pool covers both routine vacancies and launch support.** In the main fictional example, two day crews can bring the last department up to the training and quality floors by week 6 instead of week 8. Both plans still launch the last department in week 8 with two shared night posts and three weeks of extra help per launch. With three shared posts the earlier advantage returns. The model provides no evidence for the right staffing level at any actual site.

## Recreate the bottleneck

Use the [teams](../../readiness/HS-03/inputs/teams.csv), [night roster](../../readiness/HW-04/inputs/roster.csv) and [digital prerequisites](../../readiness/DH-04/inputs/network.csv). Assume the earlier connection repair for A and help-desk remedy for B are both in place. Both digital support staff and day crews are separate from night coverage. One regular trainer is available at each of A and B. C has none.

1. **Score and qualify.** Count pending training records as incomplete. Set training and quality floors to 95%, giving training a 25% score weight. B ranks highest, followed by C and A. Completing both requirements takes six day packets at A, three at B and two at C. Each crew handles one packet per week, at most one per department. [Earlier results](../launch_support/README.md).
2. **Compare two day schedules.** Score priority qualifies A, B, C at weeks 8, 3, 2. Minimum total wait with an earlier last finish qualifies them at weeks 6, 5, 2. Both total 13 team-weeks. A passing department becomes available that night.
3. **Assign night positions once.** A launch uses an extra support post for three intervals beginning that night. C also needs a continuing substitute. C therefore takes both shared posts in weeks 2–4. In weeks 5–7 C still uses one and B uses the other. A must wait until week 8 under either schedule. The two positions at C in the trace represent different jobs. [Group 1](results/mapping.csv), local nights AB, pool 2, startup 3, rank dispatch.
4. **Change just one control.** Pool 3 permits B to start in week 3 under score priority and A in week 6 under the minimum-wait day plan. Pool 1 can never supply both positions needed to start C. In this case the model names C as held and leaves the all-site finish blank.

## Does the finding depend on which nights are covered?

Each row below compares the same 330 ways to resolve the 5, 10 and 4 pending training records. The six exact groups in the [profile map](results/mapping.csv) preserve the frequencies of each rank and timing pattern. All day plans retain two crews. All rows use three weeks of launch support. Faster or slower refers to the **last launch under the minimum-wait day plan** relative to score priority. Both night dispatch rules give these same counts here.

| Local night posts | Shared posts | Faster | Tied | Slower | Incomplete rollout |
|---|---:|---:|---:|---:|---:|
| A and B | 1 | 0 | 0 | 0 | 330 |
| A and B | 2 | 0 | 330 | 0 | 0 |
| A and B | 3 | 330 | 0 | 0 | 0 |
| A and C | 2 | 0 | 330 | 0 | 0 |
| B and C | 2 | 150 | 155 | 25 | 0 |

**A reversal with the same total resources.** Set local night posts to BC, group 4, pool 2 and three weeks. Confirm all five pending at A and none at B or C. The score schedule qualifies A, B, C at 7, 3, 2. B's extra coverage finishes after week 5, so A can start at 7. The day alternative qualifies them at 5, 5, 2. B starts at 5 and needs support through 7. A now lacks a regular night post and needs both pooled positions to launch. A waits until week 8. The two-week eligibility gain becomes a one-week launch delay. Holding B to start A first cannot improve the last date.

**The objective matters too.** For group 4 with local posts AB and four weeks of extra support, two pooled posts and minimum-wait day work, rank dispatch starts A, B, C at 10, 6, 2. The earliest-finish benchmark starts them at 5, 5, 9. The final launch moves from 10 to 9 while summed waiting rises from 18 to 19. No comparison establishes that any department should be asked to wait.

## Read the limits before using the numbers

- [The source audit](sources.md) includes a two-unit comparison where a higher fraction of designated helpers coexisted with an opening-night staffing shortfall. Neither the registered scoping review nor the field examples validate the local weights or thresholds. In the 330 profiles B always ranks first initially. With local posts AB, two shared and three launch weeks, B is among the first to launch in only 180. Tied first dates count for each participating team.
- In [comparisons](results/comparisons.csv), `score` and `minimum` denote day schedules. `dispatch` governs nights. Positive `last_gain` means the minimum-wait day plan launched all sites earlier. `wait_gain` compares sums of launch dates. `extra_delay` measures last launch less last eligibility for the same day plan. In [summary](results/summary.csv), the two delayed counts refer to that additional delay. Held profiles have no all-site evaluation. Their first sites reflect only feasible launches.
- The A, B and C identities remain fixed. AC and BC are hypothetical redistributions of the same number of regular posts. The 330 profiles reuse existing fixtures. They offer no out-of-sample validation. An implementation lead and roster owner would need to confirm distinct assignments, duration, substitution authority, attendance and overlapping responsibilities. Validate on unseen locations with documented decision and start dates and independent service outcomes. [A06](../dossiers/A06.md) cannot establish adoption, restoration or employee retention. Check overlap with D04, G15, G17 and A04 before any separate research claim.

## Verify offline

From this folder use standard Python 3 and an unused output name.

```sh
shasum -a 256 -c inputs.sha256
python3 -B replay.py fresh
diff -r results fresh
python3 -B -m unittest discover -v
shasum -a 256 -c proof.sha256
```

[Historical checks](results/controls.csv) reconcile 800 original rows, 174 repeated lab rows and 492 follow-on rows. The tests [recorded here](checks.txt) independently enumerate candidate launch dates, rebuild each shift's resource use, bound daytime scheduling, check the reversal and require byte-identical regeneration. The checks were produced by the same assistant. Human verification is outstanding.
