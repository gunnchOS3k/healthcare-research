# B02 | Private receiving guard 1.2

**Local rehearsal only.** Guard 1.2 resolved the 13 prior classification disagreements on a replay of 81 synthetic cases. Across all 102 prespecified requests, nine decoded successfully with values different from the source. The receiver alone cannot detect those substitutions. Human and external assessment remain open.

## Use and reproduction

Keep the directory layout. From this folder use Python 3.14.7 and Node 24.9.0 as exercised here. The Python code uses the standard library. Use a fresh output path.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c outputs.sha256
python3 -B audit12.py replay
diff -r results replay
python3 -B -m unittest -v
```

To run [the new guard](receiver12.py) on one existing visit fixture, use the following command.

```sh
python3 -B -c 'import json,pathlib; p=pathlib.Path("../../informatics"); print(json.dumps([dict(wire=json.loads((p/"results/visits.json").read_text()),session=None)]))' | python3 -B receiver12.py
```

Pass a raw JSON array with one wire collection and one session per request. Visits use null. Motion uses the exact [local pinned session](../../informatics/HI-05/inputs/session.json). Each ordinary request produces either rows or an error in input order. Hold the **entire batch** if JSON parsing fails or a key repeats. The command exits unsuccessfully then. Do not reserialize prior to testing these conditions. A prior parser can erase information. The guard has no facility to handle real data.

## What changed

The new guard prechecks a closed field inventory before invoking the unchanged [v1.0 Node decoder](../../informatics/receiver.cjs). It checks calendar validity, canonicalizes whole seconds including explicit zero fractions, rejects simultaneous conflicting choices and rejects unknown modifiers. A comparator on a mapped point remains a hold. The only optional extension is a separate quantity at the artificial URL specified in the [design](design.md). The guard checks its shape but excludes its value from the projection. Other extensions and unsupported metadata cause a hold. Valid information beyond this local contract may also be held.

The request must use the pinned motion session. The guard verifies the session configuration and receiver files against local digests, which provide no origin authentication. It reads decimal tokens before conversion and rejects quantity values outside its local nonnegative range or unequal to the decimal rendering of their conversion. This limited test does not preserve decimal presentation or prove arbitrary precision. A fixed session, one logger, a fixed device label, the offset interval, endpoint units and the extension rule are exercise choices.

## Results and measured failures

[Predetermined design](design.md) · [Pre-run hashes](freeze.sha256) · [Comparison program](audit12.py) · [Complete case log](results/paired.csv) · [Failure register](results/register.csv) · [Totals](results/totals.csv) · [Tests](test_guard12.py) · [Recorded run](checks.log)

| Series | Requests | v1.1 gaps | D1 gaps | v1.2 gaps | v1.2 holds | Source matches | Source differences |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original | 51 | 0 | 0 | 0 | 37 | 8 | 6 |
| D1 additions | 30 | 13 | 0 | 0 | 26 | 4 | 0 |
| Further semantic probes | 19 | 14 | 11 | 0 | 13 | 3 | 3 |
| Lexical probes | 2 | 2 | 2 | 0 | 2 | 0 | 0 |
| Total | 102 | 29 | 13 | 0 | 78 | 15 | 9 |

A gap counts disagreement with the prespecified local outcome. The harness labels a hold as reject and compares returned rows with the source separately. A decoded source difference is labeled mismatch. The 38 register rows include every gap or expected source difference. Row agreement compares all available decodings when at least two exist. A and B encode the same windows, so repeated cases are dependent.

* **Prior differences.** All 51 original outcomes and the 30 D1 labels were reproduced. In the 30, v1.1 accepted nine targeted holds including April 31, and held four target matches. The guard resolved all thirteen under the local rules. [Original D1 report](../independent/README.md) and [v1.1 review](../exchange/README.md) remain available.
* **New counterexamples.** Both older paths returned matching rows despite a +14:01 offset preserving UTC, inconsistent reference type or coordinated session and provenance clock shift. The guard holds these inputs. Earlier implementations also received already parsed objects for the two lexical tests. The default parser collapsed a repeated key and rounded an edited decimal. The raw guard held both. These comparisons involve different input boundaries.
* **Unresolved fidelity.** Minute two in each motion stream had 59 received packets and speed 14.2. A coordinated substitution of zero received packets and unknown speed passed the guard. A one-minute shift to both timestamps in visit v2 retained its 30-minute duration and also passed. Only comparison against the original source exposed these three changes and six earlier plausible edits.

## Next review

Keep the synthetic source comparison separate from receiver checks. A second developer should prospectively blind a new fixture set, obtain independent human adjudication of acceptable holds, examine previously unseen metadata, alternate sources and equivalent encodings, and test an externally maintained receiving implementation under separate authorization. The same agent saw prior results and built the new guard. These exact replays do not establish FHIR conformance, error rates, interoperability or suitability for care. No submissions, external validation or release.
