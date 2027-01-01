# Voice, response and executive review

**[Open the offline dashboard](results/dashboard.html)** · [Seven-stage practice](lesson.md) · [Worked answers](key.md)

Private executive exercises 40–42 • 1 January 2027 UTC • AI-assisted. All three inputs are fictional and remain separate. No people were contacted, cases resolved or board actions taken. The [registered projects](../../inputs/handoff/control/projects_120.csv) call for a survey dashboard, complaint simulation and board decision log. The dashboard embeds the six local tables without a network connection. Its three tabs use the scenarios below.

## PE-01 • Which missing answers narrow the gap most?

Across both [scripted waves](../../outcomes/PE-01/inputs/survey.csv), A trails B by 1.285714 percentage points when each unit gets equal weight but leads by 12 points when each returned answer gets equal weight. The response coverage also differs. A West has 240 missing among 280 invitations. A East has only 20 missing among 160.

For all invitations with equal-unit weighting, the A minus B gap can range from −38.510379 to +53.972833 points. Each missing answer from a cell of n invitations contributes 50/n points of width. Learning the answer removes that much width regardless of its value. With the [survey comparison](results/survey.csv) fixed to Both, Equal and 100 checks, compare the rules below.

| Allocation | Answers resolved by cell | Remaining width in points | Checks to halve original width |
| --- | --- | ---: | ---: |
| most_missing | 100 A West | 74.626068 | 258 |
| max_width | 20 A East and 80 B West | 64.010989 | 193 |

The second rule sorts by width removed per answer. A lower-yield check cannot improve the result while a higher-yield one is still available. This objective can leave a severely underrepresented unit unaddressed. With pooled invitation weighting in this fixture each site's denominator is 440, so either allocation leaves 79.545455 points of width at 100 checks. The [coverage ledger](results/coverage.csv) preserves every denominator. Initial bounds apply before any answers are learned. Only the remaining width is determined after hypothetical checks. The earliest lead columns give the first number of resolutions that could establish a strict sign along each allocation path if all new answers favored that sign. No response pattern is observed or predicted.

## PE-04 • Preserve the first miss when trying to recover

The [routing simulation](results/recovery.csv) compares unit, central and rescue routing on the original twelve [complaints](../../escalation/PE-04/inputs/complaints.csv). Each missed first response releases a separate 20-minute administrative task when that response occurs. One additional worker handles all follow-ups. The second deadline equals the original due minute plus the chosen window. A late initial response remains late regardless of the follow-up.

**The prespecified comparison was unchanged.** With local routing, opening at zero, no transfer charge and FIFO, three first deadlines were missed. All three follow-ups met both 60- and 90-minute extensions, requiring 60 additional minutes beside 455 response minutes. Increasing the allowed time does not speed up work.

A second test fixes central routing, A opening at minute 120, zero transfer time and a 60-minute extension. Ten first responses are late. FIFO completes seven follow-ups on time. Prioritizing ready tasks still feasible by their deadline completes eight. One of ten is impossible even at release. A schedule with foreknowledge could complete nine by deliberately postponing already overdue work. For each subset the algorithm keeps its earliest feasible completion and tries every next task. An earlier finish cannot make a subsequent release harder. All tasks are still logged under both operating policies. [Case ledger](results/cases.csv) distinguishes original lateness, follow-up and unknown resolution. No service outcomes are measured.

## HS-05 • Which signals reach a constrained agenda?

The [board comparison](results/board.csv) contrasts a single value at least 16, three consecutive valid weeks at least 12, or either condition. Choose backlog counts or backlog per 100 units of weekly volume. Missing backlog and zero volume create two explicit exceptions and reset persistence. One pending entry per series combines released signals until reviewed. Oldest-first ranks by earliest signal, then highest released value and series ID. Fewest-first first considers prior review count. Neither rule sees the scripted episode labels.

For a rate-based union trigger, a review earns credit only if a signal from a declared episode reaches review during that episode. There are five declared episodes. The hindsight ceiling matches each to at most one eligible week and each week to its available agenda slots. An informed scheduler can defer repeated or irrelevant work. The actual queue lacks those labels.

| Slots per week | Lag in weeks | Rule | Detected / 5 | Hindsight ceiling | Reviews |
| ---: | ---: | --- | ---: | ---: | ---: |
| 1 | 0 | oldest | 3 | 5 | 6 |
| 1 | 1 | oldest | 2 | 3 | 5 |
| 2 | 0 | oldest | 4 | 5 | 9 |
| 2 | 0 | fewest | 5 | 5 | 8 |

At one slot, the one-week lag makes S1 and S5 unobservable in time even with hindsight. S2 remains theoretically detectable but misses the agenda. At two slots with no lag, fewest-first promotes S5 in week six before its episode ends. The [decision log](results/agenda.csv) shows each review and carry decision. A retrospective hit can repeat within a series. Distinct detection counts each episode once. The rule has no demonstrated value outside these deliberately constructed paths.

## Verification and boundaries

The [design](design.md) and [source digests](inputs.sha256) preceded the new experiments. Earlier results were known. The code reproduces 156 survey summaries, 21 complaint summaries with 252 traces and 14 board summaries with 896 trace rows, plus the lab copies. [Separate calculations](independent.py) check 36 optimal survey rows by whole-cell enumeration, 84 complaint ceilings by recursive search and 72 agenda ceilings by exhaustive week assignments. [Ten tests](test_studies.py) include a byte-identical temporary reconstruction of every table and the HTML dashboard. An optional local JavaScript harness checks all 228 interface states using in-memory elements. It does not check browser rendering or user comprehension. See the [verification record](verification.txt).

Run from this folder with Python 3.10+ and its standard library. Node is optional for the final interface check.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B run.py
python3 -B independent.py
python3 -B -m unittest discover -v
node check_view.js
```

Use `python3 -B run.py --new repeat` once to create a separate retained local copy. Human reconstruction, measurement feasibility, accessible response options, actual follow-up workload, approved escalation definitions and external validation remain open. No personal contributions, approvals, publication or deployment are claimed.
