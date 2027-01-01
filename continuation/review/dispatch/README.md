# PE-04 • Would the wrong edition survive a correction?

Private teaching exercise · 1 January 2027 UTC · [Start with the independent kit](results/practice.zip) · [Four audience plans](channels.md) · [Design](design.md) · [Instructor key](answers.md)

**Try the recall before opening the key.** An administrator preparing a simulation exercise finds a count copied from another observation window. It agrees numerically. Decide which copies need to be isolated, which source fields to check, and which judgments must remain open. No actual release, contact, removal or approval is involved. The application is an offline checker with no release mode.

## What the exercise covers

The [original PE-04 response trace](../../escalation/results/PE-04-trace.csv) and [follow-up file](../voice_response/results/cases.csv) do not establish closure. The [separate fictional resolution dashboard](../resolution/results/index.html) adds scripted returns. Use Local, one reviewer, cutoff 480 or 960, and Q08. The same 12 fictional openings appear throughout. The two exercises are observation windows in a single study. Neither supersedes the other.

| Practice plan | What to inspect | Decision reserved for humans |
|---|---|---|
| General reader | Closed now versus ever closed, and the associated description | Whether the wording, access format and audience are suitable |
| Practitioner | Reviewer time, open intervals and the case hidden by a total | Whether the source can inform an actual workflow |
| Conference poster | Three proposed panels, comparable axes, denominators and the matching accessible alternative | Venue rules, rights, authorship, blinding and prior dissemination |
| Archive | Fingerprints, parent versions, uncertainty and the scope of a correction | Stewardship, distribution terms, access, retention, destination and authority |

These are internal learner prompts and inventory records only. No release materials have been composed. The [existing privacy record](../../records/privacy.md) addresses earlier exposure. Nothing here determines the audience of any earlier copy or reclassifies historical distribution.

## Follow a figure to its evidence

1. Read [checks.csv](results/checks.csv) for one cutoff and two rules. Columns give the physical source lines, header counted as line 1. Follow [decisions](../resolution/results/decisions.csv), [case events](../resolution/results/cases.csv) and [work intervals](../resolution/results/work.csv). The existing source build's [design](../resolution/design.md) governs time and eligibility.
2. Use [figures.csv](results/figures.csv) to connect 52 proposed panel readings to source paths relative to this folder, fields, units, frames, lines, display checks, observation-window digests and panel fingerprints. Some readings are reused across panels. This is a source check, not 52 independent results. The page's embedded rows are reconciled against the CSVs. The exercise does not retest layout or accessibility.
3. Trace the affected panel through [dependencies.csv](results/dependencies.csv). Each of the 18 entries is a simulated inventory position. The [inventory](results/inventory.json) records exact parent fingerprints. A source, dashboard, rule, cutoff, plan or code change requires rebuilding affected records. Reject an old parent even if the two displayed numbers agree.
4. For a mock discrepancy, identify the earliest disputed item. Trace every dependent copy, count each once, and compare the proposed hold list against [impact.csv](results/impact.csv) after the attempt. Preserve both inventories. Keep any unlocated copy unconfirmed. Do not claim that a real recipient was reached, a saved file disappeared or a practice item was authorized.

## Rebuild and challenge

From this directory, standard Python only. The first command recomputes the packet and exports in memory and compares every byte. The second shows one correction exercise. The tests rebuild into a new private temporary directory, replay the raw input packet and try intentionally invalid combinations. The optional `--build` flag creates the results directory only when absent and refuses to overwrite it.

```sh
python3 -B rehearse.py
python3 -B rehearse.py --incident Description960
python3 -B -m unittest discover -v
shasum -a 256 -c audit.sha256
```

The [input fingerprints](inputs.sha256), [plan fingerprints](plans.sha256) and [test record](verification.txt) describe this checkpoint. Compare with a trusted copy before relying on byte identity. Fingerprints cannot establish that a claim is true, reveal unknown copies or grant permission. The checker accepts only the exact internally held inventory for inspection. A user could still copy files outside the tool. No software control here authenticates people, restricts filesystem access or substitutes for actual rights, review or authorization.
