# Decision memo · Require a source comparison before accepting a research export

**To the fictional informatics lead**

**Proceed with a second offline exchange test. Keep the original source ledger.** Two local writers and two readers recovered each of the twelve synthetic windows. All four combinations distinguished minute 7, which had no result, from minutes 1 and 10, which recorded zero. This is enough to test another implementation. There is no basis for a live connection.

## What would have escaped review?

A change from 14.2 to 14.3 degrees per second remains a plausible number with a valid unit. A change from 59 to 58 received packets still fits a 60-packet window. Both edits passed the readers' field checks on all four paths. Only the independent comparison against the retained source exposed the eight discrepancies. By contrast, the 60 deliberately incompatible cases were rejected.

| Action | Accountable role in the exercise | Evidence to request |
| --- | --- | --- |
| Before export | Source analyst | A clock, packet denominator, measurement definition and record for every expected slot |
| On receipt | Integration engineer | Unique identities, resolvable references, complete provenance targets, comparable instants and correct units |
| Before analysis | Second analyst | Match every slot and original value, including zeros, missing records and packet counts |
| On discrepancy | Research lead | Hold this collection, retain both versions, explain the difference, rerun and log the decision |

**Why it matters.** The unweighted mean of available minute summaries is 9.67 deg/s. Treating missing as zero gives 8.87. Dropping measured zeros gives 11.82. Each denominator answers a different question. None recovers the mean of all underlying individual motion samples.

**Next test.** Give the [independent assignment](challenge.md) to a second developer with no access to this implementation. Use an external R4 validator and record its version, rule set and unresolved findings. Test the agreed codes and missing-value handling with a separate receiving library. Keep any integration with real systems outside this exercise.
