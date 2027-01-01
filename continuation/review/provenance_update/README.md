# What can be traced to the January work?

**Private technical audit • 1 January 2027 UTC**

Open [the 50 candidate rows](export/index.csv) and filter by `paper_id`. Start with `use_note`, then inspect the venue and source sections. Filter [the task ledger](export/tasks.csv) by the same ID and follow its material paths into [the file inventory](export/files.csv). All paths start in `continuation/`. A vertical bar separates entries. Line numbers start at one and include both endpoints.

The session record identifies AI-assisted research and teaching work in all 50 follow-ups. **39 local statements name Codex, eight describe AI assistance without naming the tool, and three have only session-level attribution in this map.** D01, F04 and G17 stay in that third group. A policy reference to AI does not establish a particular use. The 526 task rows describe observed material within the session. They give no count of requests, human hours, contributor effort or tool interventions.

## How this extends the older record

The separate export preserves the first 14 field names and order of [the earlier ledger](../AI_use.csv). Its 218 historical rows remain outside this build. Each new row covers one candidate and one task class in the January reading folders. Multiple tasks can point to different sections of one file. A local run log or input digest supports traceability without establishing who created it. No row assigns a tool to a published original, a selected source value, an archive member, or an individual line of code.

| Historical scope | Count | Boundary |
|---|---:|---|
| Standalone teaching draft | 17 | Historical assistance, edits, dissemination and approvals remain unresolved for each version. |
| G20 component | 1 | Only QI01 from HQ-05. Keep its history separate from the G20 technical review. |
| No manuscript text in the handoff | 32 | No conclusion about earlier use of tools in project code, working notes or other versions. |

[The reviewed identity table](scope.tsv) uses the [paper register](../../inputs/handoff/control/papers_50.csv), [document inventory](../../inputs/handoff/control/draft_inventory_18.csv), [primary index](../primary/current.csv) and [completion context](../../records/reading_completion.md). B01 and C01 share WR-01 but only C01 links to a standalone historical draft. D01 and G15 similarly share PH-02. These context records, [the operator record](../../records/ai-20270101.md), [venue ledger](../venue_status.csv) and [earlier AI ledger](../AI_use.csv) are referenced by path. No governance record or manuscript enters the byte lock. Later changes to those records require a separate reconciliation.

**The date and tool fields describe the recorded session.** The operator record names OpenAI Codex running GPT-6 and delegated work in the same environment. Exact build, per-task model or agent, request times and order, prompts, responses, intermediate attempts and complete edit histories are unavailable from this audit. Twenty-five folders have a dated Python 3.14.7 check header. The D04 browser report records a browser version. These runtime observations cannot date a model invocation. Eleven folders have no standalone log in the inspected formats, even though each has test code. A design timestamp cannot fill a missing run record.

## Evidence boundaries

- **Venue evidence.** The route and source sections share files for A02, C03, D01 and G12. F01, F04, G06 and G17 point to additional shared route notes. G17 points to A07 for the linked checks. [The 344 link occurrences](export/venue_links.csv) retain addresses and line positions from the scoped venue notes, including indirect evidence and potentially inaccessible pages. This is a local index. The historical `policy_url` field stays blank because no single controlling policy or current permission was adjudicated. No live policy checks, manuscript work or clearance decisions took place in this audit.
- **Research evidence.** Twenty-four files in 18 folders are specifically identified as selections of public numbers. Other local tables and code can also contain reported values. For G20, read [the attribution note](../reading_g20/attribution.md) before [the count pairs](../reading_g20/counts.csv). Selecting values from a published figure gives no information about how its creators worked. For G09 consult [the corrections](../reading_g09/amendments.md) before comparing variance columns. The withdrawn change-frequency interpretation remains excluded. F02 and G04 have arithmetic code and checks without separate local CSV results. Never infer creation of fresh data from those checks.
- **Teaching materials.** Each candidate has a selected worked passage. Eighteen folders include additional lesson or answer files, and D04, F04 and G19 have practice pages. The [packet index](export/members.csv) identifies 23 member names across seven ZIPs. Twelve match a local file byte for byte. The other eleven may have been transformed, assembled or taken from elsewhere. Their origin and permission remain open. Check for answer material before practice, especially G17's labeled examples.
- **Illustration.** C01 contains the single standalone SVG in scope. Follow [the calculation](../reading_c01/replay.py#L281-L290), [trace](../reading_c01/results/pulse.csv), [plotting routine](../reading_c01/chart.py#L5-L59), [technical illustration](../reading_c01/results/pulse.svg) and [teaching reference](../reading_c01/README.md#L7). The chart shows samples 88–112. A separate scan of the 200-row trace finds peaks at samples 100 and 102, or 2.00 and 2.04 seconds. These values support the plotted teaching example only. The exercise supplies no evidence of a manuscript image, use of an image generator, permission to adapt artwork or approval of any submission figure.

## Who should review the record?

1. **Records steward** — Identify the exact version proposed for use. Reconcile the three evidence levels with any surviving session records, human edits, prior circulation and inherited disclosures. Leave missing information explicit.
2. **Methods and data reviewers** — Use [the 16 task classes and gaps](limits.tsv) to trace numerical inputs, exclusions, amendments and software. Independently rederive selected results. Record the person, date, version checked, discrepancies and outcome separately. No human replication or validation is recorded here.
3. **Route and rights reviewer** — Recheck both candidate routes for the actual activity, including research design, data handling, code, teaching graphics and historical drafting. Resolve failures of access, rights and any conflicts before assessing whether a permitted use or disclosure route exists.
4. **Prospective contributors** — Document actual work, oversight, intellectual decisions and critical review individually. Determine eligibility, accountability, consent and final approval only against the relevant rules and final version. The audit assigns no human roles, credit or byline entitlement. All material stays private.

## Recheck offline

From this directory, using standard Python only, run the following commands.

```sh
python3 -B crosswalk.py
python3 -B -m unittest discover -v
python3 -B crosswalk.py --export fresh_copy
```

The first command checks [the reading lock](reading.sha256) and rebuilds all five exports in memory for byte comparison. The second tests independent coverage, historical identities, assistance evidence, role limits, the pulse example, archive members, drift rejection and regeneration in a temporary folder. The third is optional and writes only to a fresh child directory. See [the design](design.md) and [verification record](verification.txt).

All 856 regular files in the 50 named folders are included apart from Python caches and Finder metadata. No external links, embedded file manifests or study scripts are executed. The audit hashes archived members in memory and never unpacks them to the project tree. A changed source stops the check. Preserve this version and review changed inputs and line assignments before preparing another snapshot. Matching bytes establish file identity only.
