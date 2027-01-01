# What changes when the counting rule changes?

[Source comparison and specialist questions](sources.md) · [Frozen design](design.md) · [Seven stages](learn.md) · [Input-only ZIP](results/practice.zip) · [Answer key](answers.md)

Private educational analysis • 1 January 2027 UTC • AI-assisted. Every itinerary, notice, volume, cost and award of hypothetical support is fictional. These examples supply no eligibility, compliance, billing, legal, clinical or financial advice or decision. All previous work remains intact.

## GH-04 • When two return trips count together

[Travel sensitivity table](results/travel.csv) · [How the programs measure travel](sources.md#gh-04--how-should-the-journey-be-counted)

A fictional community is 50 km from a service. Two round trips total 200 km. With both journeys to the same service on a Saturday and the following Friday, 200 km falls in seven consecutive dates. Postponing the second journey until Saturday leaves only 100 km in any one window. In both cases an ordinary WA one-way measure of 50 km misses its threshold.

| Route v2, no town offset | Total km | Largest matched km | NSW distance flag | WA distance flag |
| --- | ---: | ---: | ---: | ---: |
| Same service, days 0 and 6 | 200 | 200 | 1 | 0 |
| Same service, days 0 and 7 | 200 | 100 | 0 | 0 |
| Separate services, days 0 and 6 | 200 | 100 | 0 | 0 |

A Monday–Sunday shortcut misses the first case. Pooling services adds a false flag in the third. These errors appear in calendar_miss and pooled_extra. The weekly convention follows the [NSW assessment glossary](https://www.iptaas.health.nsw.gov.au/__data/assets/pdf_file/0015/353130/IPTAAS-Assessment-Guidelines.pdf#page=28). The same-service condition is in the [travel criteria](https://www.iptaas.health.nsw.gov.au/__data/assets/pdf_file/0015/353130/IPTAAS-Assessment-Guidelines.pdf#page=14).

Route v4 measures 100 km from the residence. The general WA flag changes from 0 to 1 if the assumed town measure rises from 100 to 101 km. The NSW flag stays 1. The [WA handbook](https://www.wacountry.health.wa.gov.au/~/media/WACHS/Documents/PATS/PATS-Handbook.pdf#page=4) describes town-based measurement and exceptions. Actual distances, timing and service status remain unknown. A flag cannot determine entitlement. Both compared programs are Australian.

## HP-01 • Does an old review cover a changed message?

[US and UK source excerpts](sources.md#hp-01--one-proposed-service-two-review-questions) · [Comparison](results/reviews.csv) · [Question-level ledger](results/questions.csv)

Replace the paid offer in three email templates while leaving three date-only templates alone. The office test assumes that purpose and offer checks refer to the specific text. It assumes the channel check remains current.

| Six US templates | Visible gaps out of 15 | Hidden gaps | Added repeat checks | Falsely complete templates |
| --- | ---: | ---: | ---: | ---: |
| Carry reviews by ID | 4 | 4 | 0 | 1 |
| Recheck changed fields | 8 | 0 | 0 | 0 |
| Reset every field on changed templates | 11 | 0 | 3 | 0 |

Case r6 carries two outdated reviews under ID matching. Rechecking the entire message would also discard its unchanged channel review. In the UK script the counts of missing checks match the US script, yet the version test flags five incomplete messages versus four. Case r2 has a US treatment review and lacks the UK service review. The frameworks ask different questions about [treatment reminders](https://www.hhs.gov/hipaa/for-professionals/faq/are-appointment-reminders-allowed-under-hipaa-without-authorization/index.html) and [administrative versus promotional content](https://cy.ico.org.uk/for-organisations/direct-marketing-and-privacy-and-electronic-communications/direct-marketing-guidance/identify-direct-marketing/).

These are documentation counts. A reviewer still needs to examine the message, context, scope, recipients, permissions and delivery method. No real notice was cleared or sent.

## HP-04 • Policy brief on the payment period

[Fee calculator](calculator.py) · [Comparison](results/fees.csv) · [Period ledger](results/periods.csv)

**Question.** A fictional remote service has 500 visits in six months and costs of $20,400. Under an invented 20% unpaid share, 400 visits generate payments. Can a single fee cover expenses in *every* settlement? [HHS rural workflow guidance](https://telehealth.hhs.gov/providers/best-practice-guides/telehealth-for-rural-areas/developing-rural-telehealth-workflow-and-strategy) identifies overhead and low volume as planning issues. No source supplies the exercise’s payment assumptions.

| Months per settlement | Fee floor, no fixed support | Shortfalls at $45, summed separately | Minimum flat amount each month at $45 |
| --- | ---: | ---: | ---: |
| 6 | $51 | $2,400 | $400 |
| 3 | $60 | $2,400 | $800 |
| 1 | Undefined | $3,600 | $2,400 |

**What drives the difference?** In the second quarter $9,600 in costs falls on 160 paid visits. Dividing gives $60. In month four, $2,400 in costs falls on zero paid visits. Raising the fee cannot cover that month. The $45 fee leaves the same six-month net of −$2,400 in each comparison. Under monthly settlement, two surplus months cannot offset three short months. Shortfalls are the sum of negative period balances taken as positive amounts.

**Policy choices to test.** Pooling allows high-volume periods to offset idle periods. A fictional $2,400 monthly availability payment instead covers all fixed cost and reduces the monthly fee floor to $15 at this volume and denial assumption. The minimum support column always starts from a $45 fee and reports total monthly support needed, independent of any amount tested. Under 150% demand and no support, $45 leaves a positive six-month net of $3,600 and still leaves an uncovered month. None of these comparisons estimate uptake or an actual tariff.

**Open evidence.** Reconstruct authorized service-level demand, costs, denials and timing, identify who would fund availability, verify actual contract periods and assess service continuity during idle months. Monthly settlement assumes no carryforward. The earlier lag test concerns cash timing and is kept separate.

Use Python 3.10 or later with the standard library. The calculator takes nonnegative integer demand percentages and monthly USD support, denial percentages from 0 to 100 and periods of 1, 3 or 6 months.

```sh
python3 -B calculator.py --demand 100 --denial 20 --support 0 --period 3
```

## Verification and restart

[Reconstructed historical comparisons](results/controls.csv) cover 72 summaries, 72 matching laboratory rows and 144 payment months. [Independent checks](independent.py) use calendar dates and subsets for 84 journeys, an evidence map for 36 comparisons and 576 prompts, and integer searches for 108 fee settings and 324 interval calculations. [Ten tests](test_endpoints.py) include isolated byte regeneration and archive contents. [Run record](verification.txt).

Run here with a fresh name for each rebuild. The raw tables in the practice ZIP are enough for the learner exercise. The verification commands use the preserved parent tree.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```
