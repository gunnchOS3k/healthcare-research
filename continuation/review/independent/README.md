# B02 | Independent decoder D1

**Hold for review.** A separate local Python implementation reproduced all 51 original direct classifications but disagreed with [v1.1](../exchange/README.md) on 13 of 30 prespecified new requests. The authoring agent had seen both prior implementations. Human review, independent external implementation, and blinded replication remain open. These are local synthetic experiments only.

## Evidence and replay

Read the [frozen design](design.md), [inputs and programs used](freeze.sha256), [D1 decoder](decoder.py), [comparison harness](compare.py), [paired outcomes](results/paired.csv), [diagnostic log](audit.log), [tests](test_independent.py) and [test run](checks.log). Keep the enclosing private directory structure. Python 3.14.7 and Node 24.9.0 were used. Python uses the standard library only. Choose a fresh directory for each replay.

```sh
shasum -a 256 -c freeze.sha256
shasum -a 256 -c outputs.sha256
python3 -B compare.py replay
diff results/paired.csv replay/paired.csv
python3 -B -m unittest -v
```

Engine versions can change error wording. The tests compare all categorical outcomes, targets and row-equality flags independently of diagnostic wording. The fixture harness uses the original generator and the unmodified wrapper. D1 receives only wire data and session information. It checks resource identity by type and ID, typed values, choice exclusivity, packet counts, clock and provenance consistency, visit links and duration before comparison to independently loaded source rows. Stream A and B encode the same observations. Integer and decimal representations with the same Python numeric value compare equal. A reject represents a hold or decoding failure. A mismatch means decoded fields differ from the case source. No row equality is computed unless both paths return rows.

| Direct cases | Both match source | Both differ from source | Both hold | D1 holds only | v1.1 holds only |
|---|---:|---:|---:|---:|---:|
| Historical 51 | 8 | 6 | 37 | 0 | 0 |
| Extended 30 | 0 | 0 | 17 | 9 | 4 |

For all 14 historical requests returning rows, both decoders agreed on every mapped field. Six deliberately plausible edits remained visible only to source comparison. The 17 paired new holds include all 11 tests of comparators and comparator metadata, plus two each of a fractional shift, alternative unit and other logger. This confirms conservative point handling on the tested mapped fields. Do not extrapolate from repeated cases to error rates.

## Disagreements for specialist adjudication

* **Visit start.** An invented April 31 reached the same normalized start as May 1 in the existing path. D1 rejected the calendar date. Include strict date parsing before any source verification.
* **Two encodings each of four ambiguous inputs.** Adding an extra effective type, a second component value type, a component absence alongside a value, or an unfamiliar modifier each left v1.1's projected rows unchanged. D1 held all eight. Require adjudication before treating source agreement as preservation of all relevant meaning.
* **Four conservative holds.** v1.1 searches all fields for comparator metadata, including a separate non-modifier extension. It also requires seconds without fractional notation. D1 ignored the separate extension under the stated exercise scope and accepted an exact .000 second. Both writers yielded source matches under D1 for those two variations. Relaxing a rule would require an actual inventory of permitted extensions and time precision.

D1 is a supplementary diagnostic. Never treat it as an official FHIR validator, normative profile, verified conversion engine or an approved receiver. The updated paths remain local and unmodified outside this folder. This replay does not exercise external parsers, authenticate data, establish semantic completeness, or test decimal round trips beyond these examples. A qualified independent implementer should evaluate new examples without access to expected rows, including multiple legitimate sources, permitted modifiers, unit conversions and interval quantities. Secure external authorization first. No manuscript revision, deployment or release.
