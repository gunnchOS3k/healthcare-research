# F03 · Matching a cancellation clock to a fee edition

Private technical supplement · 1 January 2027 UTC · GH-01 follow-up. No manuscript, real transactions, institution testing or submission. The [prior comparison](../crosswalk/README.md) and its original outputs are unchanged.

**Decision.** Retain a narrow map of conditional access for Columbia VA primary care in South Carolina and Helsinki health stations. Keep their 24-hour language, availability assumptions and financial authority distinct. A matched, observed cancellation rate, payer comparison and ranking remain unsupported. The [source review](review.md) identifies the responsible parties that can be named, the primary prior study, policy requirements and gaps.

## What changed

* A single minute exposed a sensitivity to how a desk closes. For an ordinary Monday 10:00 appointment, a Friday attempt at 15:00 leaves **120 minutes** under the exclusive-close assumption. At 14:59 the model gives **4,021 minutes**. Admitting the original 15:00 call gives 4,020 minutes without moving the attempt. The 3,900-minute calendar effect appears in nine Helsinki rows that repeat the same boundary over lags and VA options. This is one distinct boundary case. [Minute sensitivity](results/closing.csv)
* At 48 hours' notice by phone, increasing processing lag from zero to three hours changes the Helsinki benchmark count from four to three of five weekdays. Under hypothetical uninterrupted VA initiation the VA count stays at five. Under matched hours both counts fall together. When actual action hours remain unknown the paired denominator is zero and the disagreement count is blank. These are fictional scenarios. [Five-day counts](results/F03.csv) [Detailed clocks](results/week.csv)
* The city announced €60.60 changing to €62.20 from 1 January 2027. A static extraction of the route page would be €1.60 low on that index day. The newer fee display applied retrospectively to 31 December would be €1.60 high. Update dates alone cannot reconstruct historical page contents. [City announcement](https://www.hel.fi/en/news/client-fees-to-increase-from-the-start-of-2027) [Route page](https://www.hel.fi/en/health-and-social-services/health-care/remember-to-cancel-your-appointment-if-you-cant-make-it) [Fee page](https://www.hel.fi/en/health-and-social-services/data-and-the-rights-of-the-client/fees/fee-for-a-missed-or-cancelled-appointment) [Edition comparison](results/displays.csv)
* In 200 of 210 deliberately selected four-date sequences, the edition depends on the event used to tag it. The change falls between booking and attempt in 50, attempt and visit in 100, visit and invoice in 50. The remaining 10 stay within a single edition. No rule for an actual cross-period case was inferred. [Metadata sensitivity](results/events.csv)

## Start or verify

For independent practice extract [Practice.zip](Practice.zip) and open START.md. The kit includes the protocol, tasks, cards and inputs only. The [seven stages](learn.md) lead into a [timed decision](decision.md) with a separate [answer and scoring key](answers.md). Begin with the [protocol](design.md) and [source cards](cards.md) for research review.

From this folder use Python 3.9+ with its standard library. The earlier frozen comparison inputs and results must remain in their original relative locations for the audit. No network is required.

```
shasum -a 256 -c freeze.sha256
python3 -B -m unittest -v
python3 -B run.py rebuilt --kit Rebuilt.zip
shasum -a 256 -c proof.sha256
```

The optional rebuild requires unused output paths. The [tests](test_alignment.py) compare exact bytes under a temporary directory, walk independent calendar minutes, reconstruct edition counts by date partition and verify the practice archive. [Test record](checks.txt) · [Earlier control checks](results/controls.csv) · [Source list](inputs/sources.csv). Hashes verify current files against the recorded local copies. They provide no independent timestamp, source archive or replication by another researcher.

## Reading the tables

| File | First controls | Rows | Interpretation |
|---|---|---:|---|
| F03.csv | notice_min, route, lag_min, va_hours | 120 | Counts across five weekdays. Paired days require both modeled clocks. Discordant counts unequal flags after lag. |
| week.csv | weekday plus the four above | 600 | For each site, wait to possible contact, lead at contact and lead after lag, all in minutes. Negative means after visit time. Flags use at least 1,440 minutes. |
| closing.csv | Same as week.csv, phone only | 360 | Extra lead when the closing minute counts, with changes in initiation and after-lag flags. |
| displays.csv | index_day, source | 6 | Static extraction minus dated edition, in euro cents. |
| events.csv | booking, attempt, visit, invoice | 210 | Four edition tags in cents, range, distinct count, sensitivity and adjacent changes. |
| controls.csv | control | 4 | Both 16-row fictional baselines, 33 prior summaries and 165 support rows reconcile exactly. |

A blank is unsupported. An explicit zero is a modeled count or value. Online access assumes a visible, usable cancellation action. Phone scenarios substitute for unavailable online cancellation. Assisted clocks are withheld. No holiday calendar, actual demand, delay distribution or service coverage is estimated. The ordinary-week model and date exercise use separate data and cannot be combined to adjudicate charges.

**Hold for review.** Verify the exact version and applicability of local rules, translation and service scope, the event determining an edition, approval and exception pathways, operational ownership and payment responsibility. Obtain independently coded sources and authorized comparable eligibility and action timestamps before empirical work. Preserve assisted and non-digital denominators, uncertainty and disagreement. No external action or publication decision follows from this package.
