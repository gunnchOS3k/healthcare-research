# Who gets a place on a ten-tract list?

Private PH-02 decision exercise. Read the [design](county-design.md), [literature note](evidence.md) and [uncertainty model](sensitivity.md) before drawing conclusions. Geographic presence is a hypothetical constraint. It cannot stand in for a community decision or tell us how accessible a service is.

| Minimum per county | Lake | LaPorte | Porter | Expected units reviewed with both gaps | Change from no minimum at point values | Change under the stress model |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 8 | 2 | 0 | 247.56 | 0 | 0 |
| 1 | 7 | 2 | 1 | 240.19 | −7.37 | −17.03 to +2.35 |
| 2 | 6 | 2 | 2 | 231.92 | −15.64 | −30.71 to +2.35 |
| 3 | 4 | 3 | 3 | 205.04 | −42.52 | −72.00 to −5.61 |

**Decision for practice.** One place for each county replaces one Lake tract with a Porter tract. The estimated loss of 7.37 is small enough for its sign to change under this particular sensitivity test. A floor of three reduces the objective even in the most favorable tested comparison. No standard for a worthwhile trade is assumed. A choice could be defensible on geographic grounds even when it reduces the modeled total.

**Rebuild.** Use the ten-place, 100-draw setup in the [original exercise](README.md). Enumerate the [66 splits](county/allocations.csv) of ten places across three counties. For fixed counts, allocate each county's places in descending expected units and break exact ties by geographic ID. Any other selection in the same county can only tie or lose. For each floor discard splits below the minimum and choose the highest remaining sum. Keep those lists fixed for the stress comparison. Only tracts that enter or leave can affect the difference. Bounds compare two fixed lists and allow their order to reverse. Reoptimizing the unconstrained list for every possible population could never give a lower total than reoptimizing with a constraint.

**Independent check.** Reserve the best minimum in each county, then fill the remaining places across the three-county frame by pooled order. The results agree with the split search. From this directory run `shasum -a 256 -c county-inputs.sha256`, `python3 -B county.py /tmp/d01-county` and `python3 -B -m unittest test_county`. The [answer table](county/floors.csv) includes exact totals. Four is infeasible because twelve places would be needed. The Marion frame contains only one county, so this comparison would add no geographic information there.

**Oral challenge.** Explain why the one-county minimum can have a positive upper change even though the first list was optimal. Specify whose input is missing. Discuss contiguity, total travel time, language access and whether reviewing just one tract in a county gives its residents meaningful access. No outreach or permission is recorded.
