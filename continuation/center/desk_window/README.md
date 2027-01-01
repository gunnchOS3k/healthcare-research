# Can the research desk move within the same two paid hours?

**Private fictional exercise.** Six of 16 operating conditions admit at least one schedule with everyone placed, mean waiting at most 600 minutes per new request and at least 13 distinct records audited by hour 48. Requiring all records posted and a late-group mean at most 1,000 minutes leaves five conditions. The two end positions already reach each feasible condition. Searching every quarter-hour start, including different times on each day, adds no feasible conditions. It does expose a timing trap between two successful schedules.

[Try the lesson](lesson.md) · [Check your calculations](answers.md) · [Explore the 96 fixed starts](results/decisions.csv) · [See the feasibility limits](results/bounds.csv)

## What changes within a shift?

With 16 early and four late requests, relief at 19:00, 30 minutes of protected duty and no outage, six of seven repeated starts meet both primary requirements. At 20:15 duty interrupts the only remaining 30-minute audit window on day two. The $8 lower charge reflects one fewer audit. In this example the late group’s total wait stays at 3,810 minutes.

| Desk starts both days | Total new-request wait, min | Audits by hour 48 | Records awaiting posting | Cost through hour 48 |
|---|---:|---:|---:|---:|
| 20:00 | 11,025 | 13 | 0 | $2,208 |
| 20:15 | 10,995 | 12 | 0 | $2,200 |
| 20:30 | 10,965 | 13 | 0 | $2,208 |

With nine early requests, relief at 16:00, 30 minutes of desk duty and the second-day outage, the last placement of the desk block meets the audit minimum but leaves L20 clean and awaiting posting. Of 49 two-day timing pairs, five meet the primary pair of requirements and none complete all posts while doing so. The [group accounts](results/groups.csv) distinguish the four late requests from the initial and early groups. Timing groups have no demographic meaning.

## Read the denominators

| Schedule family | Total schedules | Meet both primary conditions | Also meet stricter conditions |
|---|---:|---:|---:|
| Same quarter-hour offset on both days | 96 | 31 | 27 |
| All ordered day-one and day-two pairs, including repeated offsets | 592 | 195 | 170 |

Each operating condition fixes the early count, relief hour, daily duty minutes and second-day outage. There are seven starts for 30-minute duties and five for 60-minute duties. These schedule counts are dependent and uneven across conditions. Do not add the two families together or interpret their counts as success probabilities.

**Common horizon.** All schedules stop at minute 2,880. Placement waits include the elapsed time of anyone still unplaced. Two repeated schedules and four ordered pairs in total have one such request. In these rows the eventual mean is unknown. Placement and posting are separate. A post authorizes the next room use in this exercise. Unposted work counts unplaced, active, departed awaiting cleaning completion, and clean awaiting post. The audit gap counts all unposted files plus posted files without an audit. Summing those gaps would count some files twice. Costs include only the first two paid days. No post-cutoff payroll or income is inferred.

## Find a row

* [Decisions](results/decisions.csv) begins with early count, relief start hour, duty duration, outage and repeated offset in minutes. [Pairs](results/pairs.csv) uses separate daily offsets. The six-part case key repeats those controls in order. An offset is measured from relief opening. Zero starts immediately.
* [Bounds](results/bounds.csv) compares both endpoints, every repeated start and all ordered pairs. A blank means no option qualifies. The displayed choice minimizes waiting among primary qualifiers, then unposted volume, then prefers more audits and earlier offsets. A frontier flag retains a row if no alternative improves one of total waiting, late waiting, unposted count and audit gap without worsening another. Identical outcomes may tie. Eligibility flags are separate.
* [Groups](results/groups.csv) contains 24- and 48-hour snapshots. Only early and late requests contribute wait. Direct costs follow the visit. [Daily charges](results/daily.csv) include direct and shared costs. Desk times here are minutes from local midnight. Day zero is the first day.
* [Office jobs](results/office.csv) and [visits](results/episodes.csv) use absolute minutes from the first midnight. An empty visit marks desk duty. Blank event fields indicate an unobserved step. For a placed visit, clear and departure denote the implied schedule, which may reach past the horizon. No post-cutoff completion earns credit.

## Reproduce

The [design](design.md), [freeze time](frozen.txt) and [source hashes](inputs.sha256) precede this simulation. It retains the [capacity model’s rules](../capacity/design.md). Use Python 3.9 or newer with the standard library in this folder. Choose a new directory for a retained replay.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest -v
python3 -B run.py replay
diff -r results replay
shasum -a 256 -c proof.sha256
```

The [six checks](checks.txt) include 32 positive-duty historical anchors clipped to hour 48. All 592 paired paths also agree with the previous minute scheduler using a separate in-memory availability calendar. No earlier files change. Independent ledger checks cover exposure, work, frontier flags and threshold ties. Both implementations share synthetic inputs and a developer. The cutoffs are invented for practice, with the audit minimum borrowed from the committee exercise. This cannot establish acceptable real wait times, staffing levels or service quality. Human reconstruction and empirical review remain open.
