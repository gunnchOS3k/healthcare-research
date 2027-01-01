# D03 · What can a listing tell us about availability?

Private methods review, 1 January 2027 UTC. **In a published audit, at least 80 of 131 calls with a network confirmation lacked an offer, even among listings selected for a positive new-patient flag.** The original five-page teaching audit cannot measure an opening at all. Its fields describe information on the page. Accuracy requires independent verification, and availability needs a separate observation at a defined time.

Read the [sources and exclusions](sources.md), [publication holds](routes.md) and [local pre-analysis design](design.md). No contact, identity records, new website coding or clinical advice. All availability scenarios for the local pages are hypothetical.

## Test a proposed edit before counting a gain

The [retained PH-03 review](../../community/protocol.md) considered five selected pages on 27 December 2026. One reader found explicit intake windows on one, explicit group information on three and explicit language information on none. Two pages had ambiguous group information and one had ambiguous hours. No page had all three, even counting ambiguity as present.

Hold the pages and underlying options fixed. Add explicit language information on each page. This could state a limitation. It does not create language support. Require intake, language and group information for the primary search.

| Reading | Pages with all fields before | After | Added documented and usable pages if 3 of 5 usable | If 4 of 5 usable |
|---|---:|---:|---:|---:|
| Explicit only | 0 | 0 | 0 | 0 |
| Include ambiguous fields | 0 | 2 | 0–2 | 1–2 |

Strictly, no original page combines explicit intake time and group information. Fixing the most frequently missing field alone therefore leaves a second barrier for every page. Under generous coding two pages acquire all fields. If exactly three pages are usable, those three could be precisely the other pages. At four, at least one newly documented page must be usable. **The actual number usable is unknown.** The zero lower bound remains possible with no assumptions about openings.

For each query, k is the assumed number usable out of n pages, regardless of documentation. If m pages gain the requested fields, at most min(k,m) gains can be usable. At most n−m usable pages fit outside that gain, leaving at least max(0,k+m−n) inside. Both extremes are attainable. This uses the same usable subset before and after. Subtracting two unrelated bounds could misstate the change. Tests try every possible placement. No unique-provider count or individual search outcome follows.

## Challenge the inference with observed aggregate evidence

[New York's published report](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=18) used simulated callers and recorded offers. Its broad network check could confirm acceptance of some plan from an insurer. An offer under the named insurance could include conditional intake. Neither establishes an appointment kept. The historical audit is separate from the local pages.

| Basis | Calls | Network confirmed | Any offers | In person | Minimum confirmed without any offer | Minimum confirmed without in-person offer |
|---|---:|---:|---:|---:|---:|---:|
| Table 14 | 396 | 143 | 56 | 33 | 87 | 110 |
| Sum of Tables 1–13 | 396 | 144 | 56 | 32 | 88 | 112 |
| Require positive flag in selection, either calculation | 356 | 131 | 51 | 29 | 80 | 102 |

The last line excludes the two plans without that selection criterion. From the detail file omit Tables 6 and 9. From Table 14 omit Rochester (Table 6 alone) and subtract Table 9 from Buffalo using the detailed counts because Table 14 does not isolate that plan. Both Buffalo aggregates agree. These are related calculations with a shared input. The 356 calls are an analysis subset, not a separately published total.

**Hand check.** Even if all 51 offers fell among 131 confirmations, at least 131 − 51 = 80 had no offer. With no cross-tab, 80–131 is the full range allowed by those margins alone. The lower edge is exact under the natural additional reading that each offer also established network status. The broad network definition and possible early stops prevent equating an unconfirmed call with a false listing. The gap encompasses more than limited capacity.

The report combines 93 incorrect numbers, disconnected numbers or unreturned calls. Even giving one additional offer to every call in that category and keeping every other outcome fixed yields at most 56 + 93 = **149 of 396**. That leaves 49 short of an illustrative half. This generous ceiling is specific to changing that category alone. No causal effect or general ceiling on directory improvements was estimated.

## Two reasons to retain uncertainty

1. [Table 6](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=25) reports 9 network confirmations and 2 in-person offers for Rochester. [Table 14](https://ag.ny.gov/sites/default/files/reports/mental-health-report_0.pdf#page=36) gives 8 and 3 for those same 20 calls. Both show 3 offers overall. The detailed adult and child totals are 246 and 150 calls versus 240 and 156 in the summary. Keep both readings and avoid profile comparisons until resolved.
2. The [Australian navigation lead](https://publichealth.jmir.org/2024/1/e60079) gives 44% alongside 43/101 for new-client or wait information. That fraction rounds to 43%. The listed categories total 40 and the update-year counts sum to 73 versus the stated 72. These are reconciliation questions, with no preferred correction. A [California study](https://www.ajmc.com/view/provider-directory-inaccuracy-and-timely-access-for-mental-health-care) measured timely access after verifying correct listings, demonstrating how a distinct, narrower denominator changes the question.

## Reproduction and review

The [frozen input list](inputs.sha256) and [timestamp](frozen.txt) precede the new page and call calculations. The [lead check](lead_check.md) has its own [timestamp](lead_freeze.txt) and was a later, explicitly post hoc check. The [program](check_d03.py) imports no previous model. Run from this folder with standard Python in the private tree.

```sh
shasum -a 256 -c inputs.sha256
python3 -B -m unittest discover -v
python3 -B check_d03.py replay
diff -r results replay
shasum -a 256 -c audit.sha256
```

| Table | Interpretation |
|---|---|
| [Controls](results/controls.csv) | 12 earlier rows plus lab copy, then 128 [budget and freshness checks](../directory_referral/README.md) |
| [Paired queries](results/paired.csv) | 182 settings keyed by region, required fields, coding and assumed usable count. Seven field subsets in three geographic frames. |
| [Source differences](results/reconciliation.csv) | 32 count checks. Detail minus summary, including the restricted derivation. |
| [Offers](results/offers.csv) | 32 settings keyed by unit, source and endpoint. The flag restriction, cities and profiles overlap. Never sum them. |
| [Contact repair](results/repair.csv) | Four favorable stress tests, with 198 as an illustrative threshold |
| [Lead](results/lead.csv) | Five arithmetic checks against the Australian article |

[Independent tests](test_reading_d03.py) enumerate local placements, every nonnegative joint table consistent with each pair of margins, and the contact threshold. They also check each plan against printed totals, verify rounding and reproduce output bytes in a temporary directory. [Verification record](verification.txt). Arithmetic agreement cannot certify extraction, accuracy or real-world access.

**Human review still needed.** Check lawful access to equivalent dated pages and recode independently, preserving disagreement. Seek authorized evidence separating content accuracy, eligibility, language and intake detail, openings at a defined time, offers and actual uptake. Avoid transferring geography or denominators. G16 concerns synthetic handoffs, C04, D04 and G19 concern other navigation tasks. None supplies local appointments. Reconsider overlap, consent, permissions, currency and authorship before any new data collection or dissemination.
