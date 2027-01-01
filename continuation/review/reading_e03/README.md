# E03 | Four received rows can still hide a proposal

**Private synthetic administrative exercise · 1 January 2027 UTC.** [Source decisions](sources.md) · [Reference register](references.csv) · [IEEE checks](routes.md) · [Frozen plan](design.md)

**Decision.** Record completion separately from row count. Keep competing proposals visible for review. Four proposals are expected, yet treating the first four rows as final misclassifies at least one slot in **28,512 of 77,760** scripted histories with a repeated delivery. In this finite exercise, a reliable indication that every proposal has arrived makes the source desk dispensable for classification. It does nothing to adjudicate a genuine conflict. These counts describe the enumerated cases only.

## What is new here

The [2019 editorial lead](https://pubmed.ncbi.nlm.nih.gov/31108511/) is uninformative for this engineering question. [REDCap’s implementation, Figure 5](https://pmc.ncbi.nlm.nih.gov/articles/PMC8435658/pdf/#page=6) already describes handling identifier collisions. [ConnEDCt](https://www.jmir.org/2020/8/e18580/) documents device assignments and different synchronization cadences. [Bayou, Figure 3](https://pages.cs.wisc.edu/~ra/Classes/739-sp20/papers/terry95managing.pdf#page=4) supplies a direct reservation-conflict precedent. None of their operating outcomes or numerical assumptions enter the experiment.

The [earlier HC-03 projection](../service_recovery/message.md) identified reserve and cancel event sets. It did not map reservations to competing visits. The [shared-visits check](../shared_visits/README.md) varied identifiers in complete one-to-one assignments. Here each desk separately makes a valid two-row proposal, but jointly the desks may agree, claim one slot for two visits or place a single visit into two slots. Completion, identifiability and substantive agreement can now fail separately. No actual scheduling activity is performed.

## Reconstruct the comparison

Use three slot labels A09, B09 and A10 from the [fictional event file](../../transport/HC-03/inputs/changes.csv). Combine them solely for this experiment with v1, v2 and v3 from the [fictional visit kit](../../labs/HI-01/practice.zip). Each desk chooses two slots in three ways and assigns distinct visits in six ways. Two desks yield 18 × 18 = 324 ordered source pairs. Each slot is empty, uniquely assigned to a named visit, or held for review. Coincident proposals for the same slot and visit agree. A slot is held if it has competing visits or any claimed visit also appears elsewhere. The [complete ledgers](results/register.csv) preserve both proposals and the full-information dispositions.

With no extra copy, four distinct full rows give 24 orders per pair. With a repeat, there are four choices of repeated row and 5! ÷ 2 = 60 orders each. Even when desk is hidden, the denominator stays fixed at the full-record history count. Repeated observed patterns are not independent observations. The receiver compares compatible complete dispositions and withholds uncertain ones. For the four-row checkpoint the receiver does not know which histories include a repeat. The repeat column below is for retrospective evaluation only.

| Checkpoint | True extra copy | Visible fields | Payload bytes | All three dispositions identified | Ambiguous slots |
|---|---:|---|---:|---:|---:|
| Four receipts | 0 | SLI | 20 | 4,752 / 7,776 | 6,480 |
| Four receipts | 0 | SLID | 24 | 7,776 / 7,776 | 0 |
| Four receipts | 1 | SLI | 20 | 19,008 / 77,760 | 107,136 |
| Four receipts | 1 | SLID | 24 | 31,104 / 77,760 | 72,576 |
| Closed | 0 | SLI | 21 | 7,776 / 7,776 | 0 |
| Closed | 1 | SLI | 26 | 77,760 / 77,760 | 0 |
| Closed | 1 | SLID | 31 | 77,760 / 77,760 | 0 |

[All 64 comparisons](results/decisions.csv) cross stage, actual repeat and 16 projections. S is site, L is two-digit slot, I is the two-character visit and D is desk. The receiver uses the same complete disposition only when every possible source agrees. An exact result can contain review holds. Each history contributes three slot judgments. In the repeated SLID case, the first four rows identify all proposals if the last delivery is one of the two indistinguishable occurrences of the repeated row. That accounts for 2/5 of orders or 31,104 histories. The remaining orders conceal a distinct proposal.

At confirmed closure, SLI is the least expensive universally exact projection tested. Five SLI rows are 25 ASCII bytes, plus one byte for closure. If an unchanged revision number and reserve action must also be sent on every row, the same case uses 36 bytes. In this experiment those two fields are constant. No implication follows for cancellations, edits to prior reservations, changing rosters, arbitrary loss or ordinary deployment costs. No four-row projection identifies all dispositions across the two hidden repeat conditions.

**Critical assumption.** The extra byte represents an independently reliable assurance of complete delivery. The mechanism needed to justify that assurance has no measured cost here. Sending a character cannot by itself establish completeness. With at most one repeat and four underlying rows, five receipts already imply completion under the stated rules. Thus the fifth receipt supplies information too. The closed repeated-row case does not isolate a pure effect of the marker. In the no-repeat case, the comparison at four rows does isolate explicit closure.

## Two ways to see the failure

1. In [witness cases 115 and 7](results/witness.csv), both desks appear to agree on A09/v1 and A10/v2. Four SLI rows show each pair twice. In case 115 that is the completed schedule. In case 7 one A10/v2 was a repeat and a fifth proposal B09/v2 changes both B09 and A10 to review. The first four projected rows cannot distinguish the cases.
2. In [cases 109 and 110](results/witness.csv) even the desk is visible. The first four rows contain two copies of A09/v1 from the left desk, an A09/v1 from the right desk and A10/v2 from the left. The missing right-desk row can be B09/v2 or B09/v3. One makes two slots compete for a visit. The other leaves three unique assignments.

The [four-is-final shortcut](results/shortcut.csv) agrees with the ledger on 49,248 of 77,760 repeated histories. It makes 20,736 premature unique assignments, falsely calls 15,552 slots empty and misses 31,104 review holds. These are overlapping diagnostic counts. A claimed assignment can itself be a missed hold. Abstaining when ambiguous prevents that error by definition when the actual source is among the permitted explanations.

## Review capacity stays separate

Across the 324 complete source pairs, 54 require no slot review, 36 require one, 162 require two and 72 require three. That is 576 slots total. [A two-slot allowance](results/work.csv) covers 252 cases and leaves 72 excess slots. Review need counts slots, without timing staff or deciding whether one conversation might resolve several of them.

The independent [HC-02 control](../../transport/HC-02/inputs/shifts.csv) models ten minutes offline and 15 corrections per block. The midday and shift-change examples both have zero pending by minute 60 but first reach zero after two and five blocks respectively. These are different fictional populations. No HC-02 throughput is borrowed for the booking review. No claim of completed reconciliation follows from either a zero queue or a known review flag.

## Verification and next gate

[Seven tests](tests.txt) independently enumerate literal delivery permutations for SLI and SLID, compare projection monotonicity and costs, verify the complete ledger and witnesses, replay all 40 original HC-03 rows, recover the HI-01 swap example, check separate HC-02 controls and rebuild the five tables. The weighted calculator and independent tests agree. In the initial build, a witness selector looked for one four-row and one five-row source with the same ambiguous full desk-tagged prefix. No such pair exists. The selector now compares two five-row sources for that case. No scoring or scope rule changed.

Run from this directory with standard Python 3.9 or later. The final command writes to a fresh directory.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c checks.sha256
python3 -B -m unittest discover -v
python3 -B compare.py replay
```

[Calculator](compare.py) · [Independent checks](test_compare.py) · [Frozen inputs](inputs.sha256) · [Artifact hashes](checks.sha256)

**Human needs.** Verify the definition of an appointment, visit identity scope, when two matching proposals represent the same request, authoritative final state, what actually proves closure, treatment of missing or superseded changes and who may adjudicate. Compare against a blinded human ledger under documented time and byte costs. Measure complete delivery, useful determinations and review burden separately. Check B02, E04, E05 and G18 overlap before allocating a manuscript claim. No novelty, institutional validation, authorship or deployment readiness is established.
