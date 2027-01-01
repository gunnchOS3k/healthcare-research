# Where an exact input match can mislead

These five checks compare new calculations against stored results after binding the correct case and time horizon. Each setting is counted once. [Numerical examples](exceptions.tsv) contains two contrasts on the same 24 OR-01 settings. [Calculation code](exceptional_inputs.py) uses no model implementation. All workshop references below were also checked against the corresponding entries of [Independent-workshops.zip](../../learning/workshops/Independent-workshops.zip). These notes reveal results and belong after a learner's first attempt.

## PH-02 • A batch prerequisite can be unnecessary for the question

The [batch entry point](../../community/run.py) calls blocks before benchmarks, reads vehicles for the common population check and runs the directory exercise later. The device and broadband comparison only needs tracts and 80 matched replicate columns. The [PH-02 practice kit](../../labs/PH-02/practice.zip) includes both.

The independent check matches each geography's two replicate denominators before aggregating, sums counts first, recalculates regional ratios and their margins with decimal arithmetic, and ranks by the smaller relative gap. It matches all seven outputs across 30 settings, including the exact selected ID order, with a tolerance of 10⁻¹¹ percentage points for the two rates. At central thresholds with a positive household floor, 65 of 201 eligible areas exceed both reference shares. This establishes that the vehicle and page coding files are unnecessary for this particular calculation. It does not validate separate vehicle estimates.

## OR-01 • Staging an old file does not make it the stress population

The [reference challenge](../../../projects/OR-01/challenge.md) supplies 200 daily lists. The [extension function operating_rooms](../../extensions/ops/run.py) generates 400 days from a different seed, despite the original cases being present in the module. The [Overflow packet](../../learning/core_packets/overflow.zip) supplies these in inputs/blocks.csv. Separate reconstruction from the [generator specification](../../../projects/OR-01/generate.py) checks both streams by day, position, procedure and recovery duration.

At one bed, zero buffer and no carry, the base file produces 286 unresolved of 1,023 scheduled. The extension produces 525 of 1,995. Retrying on the next day of each pair brings unresolved bookings down to 446 but produces 714 deferrals. A booking may be deferred twice. All 24 settings match scheduled bookings, unresolved bookings, deferral events, overtime and the score per original booking. The score allows half a unit in the sixth decimal. Paired differences and intervals were outside this check.

## PH-01 • Same project ID, different evidence

The [reference challenge](../../../projects/PH-01/challenge.md) supplies three area and household files. The [new calculation](../../extensions/people/run.py) uses households for a separate area table. Its 24 travel settings depend on the four-row itinerary supplied separately in [Transit](../../learning/field_packets/transport_bound.zip). For a return to exist, the earliest feasible start must leave enough time for the visit before closing and to walk back before the latest listed return. This alternative test reproduces four trip flags and their sum for every setting. At Tuesday's closing time with a five-minute walk, no delay and a 120-minute visit, two departures fit. The calculation cannot verify actual passage or service. The constant route-verification field is excluded.

## PH-03 • Keep historical labels out of the first attempt

[The base kit](../../labs/PH-03/practice.zip) gives five page identities and asks for new judgments. Directory identity alone cannot recover what was seen historically. [Freshness](../../learning/service_packets/directory_referral.zip) contains the exact historical classification file at inputs/PH-03/codes.csv. Opening this first reveals the earlier classifications. Treat prior exposure as guided practice. Save a separate attempt before comparing codes and keep review dates distinct.

With the saved codes, tallying missing-page sets and their union reproduces the historical five numeric columns across the 12 ambiguity and omission settings. Four pages lack explicit intake hours under the strict rule and three under the generous rule. No page was visited or recoded. The saved labels have no demonstrated current validity.

## HE-04 • A judgment changes the score

The [base kit](../../labs/HE-04/practice.zip) gives a case and eight scripted responses. The [training program](../../training/run.py) uses an additional [rubric](../../training/rubric.md) under its freeze and [feature file](../../training/features.csv) in the scoring calculation. Reconstructing supported and passing sets from those recorded features confirms all six numeric outputs across 36 scoring configurations.

One sensitivity changes only the carryover feature for script G from one to zero in memory. With linked responses, zero style credit, a threshold of six and the evidence gate enabled, the passing count changes from three to two. This shows why the recorded decisions matter. It neither adjudicates G nor demonstrates disagreement by any real reviewer. For practice, record each dimension and reason before consulting instructor classifications.
