# Access and outreach · Projects 67, 71 and 72

Private follow-ups, 1 January 2027. All three [earlier pilots](../../outreach/README.md) use independent fictional settings. No real geographical estimate, referral, workshop observation or contact was used. Start with the [three-table input packet](results/inputs.zip) and [seven-stage exercises](learn.md). The [worked key](answers.md) is separate.

## PH-04 · Unequal uncertainty by neighborhood

[Scenario map](results/area_map.svg) · [Weighting table and interpretation](map.md) · [90 comparisons](results/PH-04.csv) · [1,875 joint allocations](results/profiles.csv)

At 40 weekly hours with equal population and need weights, Center stays at 12 hours across all five shared assumptions. Independent choices for each neighborhood yield 10–14 hours. Four of the 125 combinations favor Center relative to its population share, 31 reduce support and 90 preserve it.

Select total hours, need weight, linked or independent fractions and area. The low and high profiles are the first West/Center/East percentages yielding the respective extremes. Negative changes represent fewer hours. These are sensitivity bounds on a finite grid. G07 and G15 still require justified need and service definitions, validated geographic alignment, travel, use and adoption evidence.

## CP-03 · Two stages of a stalled handoff

[Offline dashboard](results/dashboard.html) · [Proposed charter](charter.md) · [72 comparisons](results/CP-03.csv) · [Ticket ledger](results/tickets.csv)

On day five after day-two review with four backups and two daily update slots, reassigning a released slot raises acceptances from seven to eight. Timely updates remain five. One ticket gains a timely update and another loses one.

Select target, review day, backup slots, dispatch rule and daily posting capacity. Acceptance and update counts use the same eight tickets through the target. Filled, unused and recycled refer to the full backup decision even if it occurs later. Blank dates mean no planned event. G16 needs independent workflow, privacy and staffing review, defined communication evidence and validation of displacement. No partnership or service receipt is established.

## HE-05 · Sharing a phone session

[Mobile workshop](results/workshop.html) · [Print checklist](checklist.md) · [192 routes](results/HE-05.csv) · [576 task decisions](results/checklist.csv)

At 100 kbps with Compact materials and every task retried, all three fit individually in 35 seconds. Sharing 35 seconds and 350 kB permits only two. Prioritizing preparation reduces that to one. These results cover file transfers alone.

Select speed, version, retry pattern, total seconds, data cap in decimal kB and objective. Single 35 ignores the shared limits. A task time of −1 means no connection. An empty route spends zero and completes no digital tasks. D04 requires reviewed task definitions, assistive technology configurations, measured connections, support availability and authorized independent usability evaluation.

## Offline reproduction

The [design](design.md) and [input list](freeze.sha256) precede the comparisons. [Controls](results/controls.csv) match all 594 earlier data rows. The [tests](test_outreach.py) independently verify allocation, event order, budget choices, archive contents, local links, generation and display records. A local Node runtime, if installed, additionally executes all 264 control combinations against a simulated document. This checks selector output only. Real device rendering and accessibility remain untested. Both HTML files use local scripts and can open without network access. No personal details or scores are saved.

[Recorded checks](checks.txt). From this folder use Python 3.9 or newer with the standard library. For an optional regeneration, select a new output name.

```sh
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
python3 -B run.py --output replay
```
