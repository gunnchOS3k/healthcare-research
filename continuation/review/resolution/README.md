# PE-04 | A complaint can reopen

[Open the offline resolution dashboard](results/index.html) · [Practice packet](results/practice.zip) · [Seven steps](learn.md) · [Answers](answers.md) · [Frozen design](design.md)

**Private administrative simulation, 1 January 2027 UTC.** All 1,008 earlier routing and follow-up rows still show unknown resolution. A separate [fictional script](scripts.csv) assigns evidence delays, review time and possible returns to the same 12 case IDs. It creates a classroom example of confirmation and reopening. It supplies no evidence about actual outcomes. This supplement changes no source files, manuscripts or approval records.

## What the decision changes

Open the dashboard at Local, one reviewer and minute 480. The left queue uses eligibility time. The right queue gives priority to the oldest original opening among cases ready now. Both reviewers start with identical inputs and have the same 480-minute budget in their separate replays.

| Queue rule | Late responses | First closures | Closed now | Reviewer minutes used | Unresolved case-minutes |
|---|---:|---:|---:|---:|---:|
| Ready first | 3 | 7 | 6 | 415 | 3,715 |
| Oldest opening first | 3 | 7 | 6 | 415 | 3,550 |

**A count of closed complaints misses 165 minutes of difference.** Open Q01 to see why. Its first confirmation and return are unchanged, but the second closure moves from minute 360 to 250. Q08 waits 65 extra minutes. The net reduction can obscure who waits longer. In the delayed local scenario with two reviewers at 480, the same rule change raises the number currently closed from seven to eight while increasing accumulated unresolved time by 55 minutes. Neither objective settles the other.

## How to read the records

* [Decisions](results/decisions.csv) contains 60 rows keyed by route, reviewers, cut and rule. Each row uses the same 12 openings. Do not combine runs as if they were different people. Work and idle minutes count resolution reviewers only.
* [Case histories](results/cases.csv) contains 720 rows. Source response and delay fields remain visible beside an unknown source outcome. The four simulated states are pending, resolved once, reopened and pending, and reclosed. A blank date means no such event was observed by the cutoff. First-closure age ends at closure or administrative censoring. The separate unresolved measure adds any subsequent open interval.
* [Risk counts](results/risk.csv) contains 655 age rows. First closures leave the risk set permanently. Cases without a first closure remain at risk through their observed age. Every case can be compared at 240 minutes since opening. A return window starts later, at first closure. Its full-window denominator changes by scenario. The lower and upper return counts use **all first closures** as denominator and conceal future scripted events. They describe what is still possible from the current observations, with no statistical confidence claim.
* [Work ledger](results/work.csv) contains 855 observed review intervals. For an interrupted interval the observed end is the cutoff and complete is zero. A five-minute start on Q09 earns no early closure credit in the initial comparison.

## Check and rebuild

From this directory, using Python 3.10 or later with only the standard library, run the following. The last command writes a new copy in a local folder of your choosing. The original frozen inputs must remain in place.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B -m unittest discover -v
python3 -B study.py replay
```

The [tests](test_resolution.py) reconstruct 21 historical routing settings and 252 trajectories, then 84 follow-up settings and 1,008 case records, including the maximum feasible timely count. A separate minute-by-minute replay starts from the two files in the practice ZIP and checks all 60 new decisions, histories, risk counts and work intervals against a scheduler that jumps between events. Other tests check censoring at ties, future-event suppression, embedded data, kit isolation and identical bytes on a clean rebuild. The [browser test](browser.cjs) is optional and uses local Chrome and Playwright. The parent verification run passed 360 paired views at each of 1,366, 390 and 320 pixels with no page errors or external requests.

**Remaining work.** The script permits at most one return, uses a staffed-minute clock and holds Q11 beyond the last cutoff. It ignores varying skills, disputed confirmations, new arrivals after the fixture and return ascertainment failures. Human reconstruction, evidence that a confirmation represents a durable remedy, lawful access and institutional review for any future real case study, staffing validation and user testing remain open. AI-assisted calculations and technical checks do not establish human review or professional competence.
