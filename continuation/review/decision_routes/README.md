# Six MDM Policy & Practice options

Paused 1 January 2027 UTC. [Policy review](rules.md) · [Inspection plan](design.md) · [Placements](routes.csv) · [Source inventory](sources.csv) · [Measured controls](controls.csv)

No use of the material in a journal is cleared. The six options have 60 earlier activity records. They do not establish the full origin of the inputs or any author's personal verification. Preserve the three existing teaching texts and review all seven recorded earlier versions before deciding whether any part is eligible.

| Exercise | Risk if evidence is combined |
| --- | --- |
| A03 | Neither literature row supplies the local district and week keys. Check units separately from staffing feasibility. |
| A05 | The two input files are byte-identical. Counting both gives one budget twice. |
| F02 | There are 2,400 month and entry pairs but only 1,028 month and draw pairs. Drawing the same value does not identify the same task. |
| G04 | All 12 months align but every member count differs. Neither table supplies individual identifiers. Keep cash ledgers separate. |
| G09 | All 206 geographic rows match on both point counts, including five with zero households. This cannot verify the eight fictional sites. |
| G12 | Three bids promise every control. Two have all checks verified. One would retain all checks within the age rule a day later. |

Run `python3 -B inspect_inputs.py` then `python3 -B -m unittest discover` here to recheck. These are file and consistency tests only.
