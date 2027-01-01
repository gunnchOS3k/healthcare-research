# RA-04 · Fictional routing desk

The administrative endpoint is delivery to an internal human review queue. No finding about permissions or the merits of any packet follows from delivery.

```text
Open office day
      |
Choose latest active version for each packet
      |
Check all three dates and record every gap
      |
      +--- Copy unavailable? -------- yes --> First hold 1
      |
      +--- Use-scope record missing? - yes --> First hold 2
      |
      +--- Routing note unavailable? - yes --> First hold 3
      |
Complete current file, first hold 0
      |
Wait for next scan if this version has never been queued
      |
Queue once, with due day equal to scan day plus transit
      |
Wait for due day and a receiving slot
      |
Validate version again -------- obsolete --> Block, charge one slot
      |
Current version --> Deliver to human review queue
```

Each morning the daily cleanup alternative removes all superseded pending entries, including those still traveling, before the scan. These removals use no receiving slot. The arrival alternative retains older pending entries until they are checked at a slot. In either case, a revised version must qualify independently. A first hold does not erase later gaps. Zero means absent throughout that version. A positive record dated today is present.

## Trace a revision

Open [the tracker](results/tracker.csv) with use-scope delay zero on day 20. P04 version two has a missing use-scope record. P09 version two lacks the routing note. P11 version two has all three gaps. These three packets therefore contribute **five** missing items. An incorrect lookup combining any available version would send all three.

Now follow [P01](results/handoffs.csv) under five-day scans, three days of transit, one daily slot and no added delay. Its initial version is complete on day 3 and queued on day 5. The version changes at opening on day 8, exactly when receipt is due. Arrival validation blocks the old entry on day 8. Daily cleanup removes it at opening instead and P02 takes the slot. The revised P01 becomes complete on day 14 and is queued on day 15. It reaches the desk on day 18.

## Reconcile the desk

Count the twelve latest versions in five categories at the cutoff. Add current transfers, held files, complete but unscanned files, transfers in transit and entries waiting for a slot. Reconcile total receiving slots used separately as current transfers plus transfers since retired plus blocked attempts. A valid transfer that later retires still consumed a slot. A zero date for a queue or resolution step means that step has not occurred within the observed window. A positive due day after day 30 is possible.
