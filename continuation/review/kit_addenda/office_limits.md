# Independent reconstruction · RA-01, RA-03 and RA-04

Open the [seven-stage exercises with links to the three input tables](lesson.md). Derive the historical controls with the [original pilot protocols](pilot.md), then apply the [extension rules](design.md) separately. Work offline in a fresh folder. All office cases are fictional and deterministic. No seed, real paperwork, permission or institutional decision is involved. Preserve first attempts, a trace, boundary checks and your oral defense. Test reproducibility against your own independent rebuild.

## RA-01 · Startup queue

Join the first version's protocol, rights and routing dates to the startup rows by packet identifier. The worksheet date exists in the startup table alone. Use zero as absent, even for accelerated documents. Keep the original due date. On an open day assign each free seat in order at opening. An assigned day counts as the first day of work. A setup requiring one day finishes at that day's close, with the seat usable again next opening. For the earlier comparisons retain version 1, no rights delay and one acceleration at a time. Permit the historical drain through day 60. The extension stops at day 30 even with pending work.

For the historical delay components, write P for the final paperwork date and W for the worksheet date after any acceleration. For eligible packets the common elapsed interval is min(P,W) − 1 days. Allocate the remaining difference to the later prerequisite. Count every ready day still waiting at close before the first shift as a queue day. Count a closed day during unfinished setup separately. Deadline status is assessed at the close of that day. Do not let a later version change rewrite that historical snapshot.

## RA-03 · Quarter

The original 12 plans cross weekly relief of **0 or 12 hours**, teaching targets of **8, 16 or 24 hours** and either no absences or eight hours lost in each of weeks **4, 8 and 12**. Begin with zero carried requests. Each week add paid relief and subtract absence before assigning hours. Keep coverage and teaching shortfalls in hours. Issue only intact four-hour research blocks to the oldest requests, including current requests when earlier ones clear. Idle whole blocks and unusable residual hours are different quantities. End the calendar at week 13. For the extension keep each relief vector fixed when testing the other attendance pattern.

## RA-04 · Dates to reconstruct

The five original snapshots are office days **5, 10, 15, 20 and 30**. Compute each twice with rights delay **0 and 5 days**. Delay only positive rights dates. The active version is the latest one effective at opening, including revisions made on the snapshot day. Count each of the three missing fields, then assign a single first hold in protocol, rights, routing order. Code no hold as 0 and those first holds as 1, 2 and 3. Flag a false route if the active version is incomplete yet each field could be found somewhere among versions active by this day. Exclude future versions from that test.

For the extension build all 30 daily snapshots before adding scans, transport and receiving capacity. A superseded file loses active status at opening. Day-end waiting counts only current files that are complete and still awaiting a successful transfer. Test a missing zero date, a receipt exactly due today and a revision on the receiving day.
