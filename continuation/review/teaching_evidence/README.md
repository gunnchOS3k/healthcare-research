# Teaching evidence · Projects 118–120

Three private, fictional extensions of the [training pilots](../../training/README.md). Each tests a different way an apparently good result can conceal an error. No learner, employee, service log or independent rating was observed. No learner completion or professional qualification is implied.

[Input-only practice archive](results/inputs.zip) · [Seven-stage exercises](learn.md) · [Worked answers](answers.md) · [Frozen design](design.md)

## HE-02 · Trace the source of a misleading total

[12-minute card lesson and worked example](dashboard.md) · [256 comparisons](results/HE-02.csv) · [Visit contributions](results/visits.csv)

Select the edited packet, rows or visits, checking order and number of source checks. Packet words can combine. Copy adds an attended B, swap changes D to attended, drop removes C and mix adds a canceled B. Flagged order inspects groups with other than one card first. Absolute error sums the absolute difference for each visit individually.

With copy_drop, row counting and one check, alphabetical review reports the expected three visits yet misstates two contributions. Flagged review reports two visits but leaves only one wrong contribution. A second flagged check restores the missing visit. A single changed status can remain invisible to the row-count screen. The exercise assumes a complete roster and a perfect source check at fixed cost. It establishes no dashboard reliability outside these cards.

## HE-03 · Test onboarding against support capacity

[Onboarding plan, four skill checks and gap analysis](onboarding.md) · [240 comparisons](results/HE-03.csv) · [Ticket dispositions](results/tickets.csv)

Select course, day share of four desk slots, failure pattern and verified shifts. With Reports, two slots per shift and both failures on day, moving one assessment block from night to day raises the visible backlog from zero to one. Total unresolved falls from two to one. A spare night slot cannot serve the remaining day request. Assessed attempts are detected perfectly in this illustration. Skill prevalence, shift-level practice evidence, support duration and assessment costs would need independent measurement. A06 cannot infer site readiness from a course label.

## HE-04 · Distinguish a quantity from its role

[Leadership case pack, scoring anchors and examples](leadership.md) · [24 unlabeled scripts](stimuli.csv) · [24 comparisons](results/HE-04.csv) · [Script checks](results/ratings.csv)

Select action, phrase order, first or linked answer and scoring rule. In each linked group of six equal-length scripts, checking the values without their roles passes two unsupported responses. Checking which group gains and which loses passes neither. This follows from the scripted grammar. The three automated checks cover factual content only. The facilitator's fuller assessment remains untested. First-only excerpts repeat and the task changes after the update. No effect of linked teaching or assessor agreement is estimated. A07 and G17 still require independent material, permission for any human work and calibrated review.

## Rebuild and inspect

Use Python 3.10 or later from this directory with a fresh destination. No external packages or connections are required.

```sh
shasum -a 256 -c freeze.sha256
python3 -B run.py --output rebuilt
python3 -B -m unittest -v
shasum -a 256 -c proof.sha256
```

[Control reconciliation](results/controls.csv) covers 4,228 original rows across five files. [Eight checks](checks.txt) verify signed contributions, explicit ticket sets, preidentified script clauses, order invariance, input-only archive and byte regeneration. The original designer feature table is used for control replay only. The practice ZIP contains the original five input files and the new blind script table. It excludes keys, labels and code. Keep leading zeroes in ticket identifiers.
