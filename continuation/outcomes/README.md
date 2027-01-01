# Missing records and survey responses

Private synthetic pilots. [Design](protocol.md) and [pre-run fingerprints](freeze.txt) precede the first run. From here run `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v`. Python 3.9 or later, standard library. Deterministic arithmetic compares exact fractions before printing six-decimal tables. The plots round to two decimals. All inputs are invented. Known results describe only observed records. Alternative assignments neither estimate the missing statuses nor establish a probability of reversal. A flip requires a strict sign change. A tie is separate.

## HQ-03

[Input](HQ-03/inputs/cohort.csv) • [Guide](HQ-03/learn.md) • [Blank exercise](HQ-03/challenge.md) • [Key](HQ-03/answers.md) • [Decision](HQ-03/memo.md)

The [attrition table](results/attrition.csv) reconciles screened discharges through exclusions, eligible, known, events, clear and unresolved. Each row is one program, channel and phase. Both pools the channels. Found counts move records between status categories at reconciliation. The [grid](results/HQ-03.csv) and [plot](results/HQ-03.svg) use scenario percentages among unresolved statuses. The [integer assignments](results/assignments.csv) enumerate feasible additional event counts. Extremes assign every unknown in one arm and none in the other. No clinical attribution or intervention effect. G08 needs separate evidence on actual ownership and timing.

## PE-01

[Input](PE-01/inputs/survey.csv) • [Guide](PE-01/learn.md) • [Blank exercise](PE-01/challenge.md) • [Key](PE-01/answers.md) • [Decision](PE-01/memo.md)

The [representation table](results/representation.csv) tracks unit invitations, returns, favorable answers, nonresponse and unit weights within site. Both pools waves. The [dashboard](results/PE-01.csv) and [plot](results/PE-01.svg) contrast equal unit and pooled denominator weighting. Missing flip compares a scenario against observed responses. Weight flip compares methods in the same scenario. Bounds are sharp under unrestricted missing outcomes because assigning every missing answer favorably at one site and unfavorably at the other maximizes the difference. G06 would need separate measurement to relate waiting to experience. No linkage exists here.

A human reconstruction, independent assessment of measurement quality and authorized empirical comparison remain open. No personal records were used.
