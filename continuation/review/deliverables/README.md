# Evidence desk for the 120 projects

[Find a project](index.html) · [Original gaps and additions](evidence.csv) · [Supporting file digests](files.csv) · [Original sequence](../../inputs/handoff/control/projects_120.csv)

Open the local page and select **Five initial gaps**. Pick an ID to see the requested output, original evidence, separate supplement and the next check. To work without examples, download the blank kit and start in a new folder. Open the workshop for a follow-up. Reserve the answer key, worked memo and comparison until you have recorded an attempt. The page has no account, submission form, analytics or saved personal progress.

## What the review measured

On 1 January 2027 UTC the initial inspection found **115 requested outputs present and five partial** across 120 projects in the private working copy. A project is counted once even if multiple outputs are requested. The screen included files already built for the reference projects and later technical additions through the [four-study checkpoint](../../audit/20270101-r14.json). The review team used the [handoff](../../inputs/handoff/Codex_Healthcare_Continuation.md) as the specification and inspected study outputs, guides, raw kits and supplements. The observations are AI-assisted desk checks, without independent human grading. Each record names the specific supporting artifact and a limitation or verification step.

**Present** means that an identifiable, usable version of each named deliverable was located, including synthetic or illustrative versions when the exercise calls for them. **Partial** means a named piece was absent or only represented indirectly. **Missing** would mean the requested work lacked substantive evidence. **Supplemented** marks the original gap and links the subsequent work addressing it. These judgments concern the deliverable only. They do not clear any scientific, professional, learning or publication gate.

| Original gap | New material | Boundary retained |
|---|---|---|
| [PE-02](index.html#PE-02) lacked a completed journey map | [240 paired journeys](../trace_maps/index.html#journey) | First-day synthetic walkthrough. The longer series is separate. |
| [HI-04](index.html#HI-04) lacked completed workflow diagrams | [Retyping, copying and confirmation](../trace_maps/index.html#forms) | Four fictional forms, with separate failure probes. |
| [PE-04](index.html#PE-04) followed complaints without observing resolution | [Closure and reopening dashboard](../resolution/results/index.html) | Separate fictional scenarios. The original unknowns remain unknown. |
| [GH-03](index.html#GH-03) had a definition chart without a published matched pair | [2015 survey comparison](../exchange_rates/index.html) | Historical, self-reported capability. The 2024 comparison is still unsupported. |
| [FS-04](index.html#FS-04) lacked complete ranks and balanced budgets | [Check installation choices](../energy_rank/results/comparison.html) | Illustrative prices and hours. Feasibility depends on timing and the assumed capital cap. |

## Traceability

- Initial judgments are preserved in four source tables covering [1–18](references.tsv), [19–52](early.tsv), [53–86](middle.tsv) and [87–120](late.tsv). [Additions](additions.tsv) are tracked separately. Source paths are relative to continuation. Paths starting with two dots point to frozen reference studies in the same private copy.
- The project list and questions come from the original handoff. The evidence basis comes from the [study catalog](../../labs/catalog.csv). Supplemental evidence may use a different basis, particularly the 2015 survey. Each supported file has a role and SHA-256 digest. Files serving several projects retain separate links, not independent claims.
- [Workshop records](../../learning/workshops/packets.csv) map 139 exercises to 71 packets. Every original kit and workshop digest is checked against its catalog. The reader links related dossiers by original registry ID. For the full candidate review see [venue status](../venue_status.csv). A project link is not approval to repurpose content.
- Run `python3 -B build.py` here to compare the page and both exports to the source tables. Run `python3 -B -m unittest discover -v` to check identifiers, links, archive integrity, statuses and counts. Use `python3 -B build.py --write` only after reviewing changed evidence and updating the source observations as needed. File hashes detect changes. They cannot decide whether a new analysis is true.

A human reviewer should trace at least one input through the computation and decision, change an assumption, and document what still fails before assigning any further status. Keep learner work and real professional evidence outside this research copy.
