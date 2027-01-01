# Readiness • linked synthetic tests

From here run `python3 -B run.py --output replay` and `python3 -B -m unittest discover -v`. Python 3.9+ standard library, deterministic, no network. See [pre-run plan](protocol.md) and [hashes](freeze.txt). Separate training files stay under each ID. The shared fixture represents fictional service teams. No launch, learner or employer performance is established.

| Exercise | Data and output dictionary |
| --- | --- |
| [HS-03](HS-03/learn.md) | Recorded completions and unresolved statuses divide by eligible staff. Quality passes divide by reviewed records. [Scores](results/scores.csv) gives percent values, weighted points and weeks. In [selection](results/HS-03.csv), 1 is A, 2 B, 3 C and 0 no choice. A change requires an eligible alternative. |
| [HW-04](HW-04/learn.md) | [Coverage](results/coverage.csv) records unique trainer assignments and shortfall slots by shift. [Readiness](results/HW-04.csv) requires full coverage throughout. Night relief 1 means eligible. |
| [DH-04](DH-04/learn.md) | [Site checks](results/DH-04.csv) use successful connection attempts, local help staff and one planned batch of manual tasks. Reason counts can overlap. No individual experiences are measured. |

[Combined result](results/combined.csv). Under conservative training assumptions at baseline C ranks first and clears digital requirements but has no night trainer. No team clears all gates. One unrestricted relief person lets C pass. Without relief, after two weeks, the paired remedies instead qualify A and B and B outranks A. One cannot infer the answer from separate counts of passing sites. Recheck actual roles and possible double booking.

A06 needs independently justified thresholds and validation on held-out profiles. A04 staff retention and D04 or G15 adoption would require other evidence. The original exercises are preserved in [admin.py](../models/admin.py).
