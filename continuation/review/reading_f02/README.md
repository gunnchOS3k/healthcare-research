# F02 • Who absorbs correction time?

Private read-only evidence check · 1 January 2027 UTC · EX-03 teaching files

[Publisher checks and restrictions](routes.md) · [Primary studies and arithmetic](sources.md) · [Search](search.md) · [Scope](design.md) · [Verification](verification.txt)

**The only fee-covering workflow in the saved interruption ledger has 467 seconds of annual headroom.** The eight nonnegative rows differ in recovery options that never activate. All describe the same undisturbed 20-second repair path. The 144 settings have 108 complete paths and 36 incomplete ones. The incomplete paths preserve blank benefits. These are repeated fictional controls. No cash, eligibility, accurate completion, safety or actual staff savings can be inferred.

### Reconcile the existing balance

1. Read physical line 4 of [EX-03](../../ergonomics/results/EX-03.csv), including its header in line numbers. Setting 100-20-300-0.5 means full intended uptake, 20 seconds per correction, a $300 fee and half conversion of positive released time. The [teaching table](../../labs/EX-03/comparison.csv) duplicates the ledger byte for byte. Use it once.
2. Across [2,400 existing entries](../../ergonomics/EX-03/inputs/entries.csv), 214 outages default to manual, 2,186 use the interface and 421 of these require correction. Comparing final seconds to manual in [the action ledger](../../ergonomics/results/replay.csv) yields 74,867 seconds. Deduct 14,400 training seconds once. The remaining 60,467 seconds are worth $302.335 under the exercise's assumed $36 per hour and half conversion. The fee consumes 60,000 of those seconds, leaving $2.335. Keep fractional dollars to reconcile the original.
3. Contrast [interruptions](../workplace_tasks/results/EX-03.csv), line 91. Every fifth correction interrupts 84 cases. Checkpoint with text adds eight seconds plus a second verification for each. Their sum is 2,108 seconds, making the balance (467 − 2,108) × $0.005 = −$8.205, despite 972.65 saved minutes. On the adjacent voice-only checkpoint row, 84 remain on hold. That route cannot be valued as complete.

### One limit, several possible explanations

For this positive-time example, let U be extra uncounted work seconds absorbed within the original half-converted pool, V be additional fully paid seconds at the same stated rate, and R be seconds of the 8,420 already counted correction seconds that instead consume fully paid time. The categories must be disjoint. Repricing replaces a half-rate debit with a full one. It adds only the difference. If the original savings pool stays positive, the exact condition for a nonnegative balance is

**U + 2V + R ≤ 467 seconds.**

* If all uncounted time is in the original pool, the ceiling is an average 0.213632 second per assisted entry, 2.182243 seconds per fallback or 1.109264 seconds per correction when only one category is affected. These allowances are alternatives. Zero is the balance at equality.
* Fully paid extra time alone can reach 233.5 seconds. Repricing existing corrections alone allows 467 / 8,420 = 5.5463% of their seconds. At exactly 20 seconds apiece, 23 whole repairs leave $0.035 and 24 leave −$0.065. This is an accounting bound, with no evidence of transfer, staff qualification, price or payment. Crediting pooled savings while charging the entire transferred repair twice would understate the balance.
* With no additional charge the paid conversion needed is 30,000 / 60,467 = 49.61384%. The script does not observe a shift reduction, payment transaction or unobserved verification time. The implied precision describes the file arithmetic alone.

### Preserve the decision boundaries

The [Spanish publisher report](sources.md) uses consultation-level duration. Its 93.9% text-similarity score cannot supply a 6.1% mismatch rate. A separate Hawaiian study counts note time per appointment or day and self-audited editing. Its four displayed confidence interval centers need clarification before reuse. Do not import either time measure as administrative correction time.

* [E04](../backup_operations/costs.md) values messages delivered by a deadline. Under peak loss both backup routes deliver ten more priority messages, while the ordinary gains and charges differ. Timeliness cannot certify content.
* [HI-04](../event_order/results/hi.csv) has four undated scripts. Last arrival gives two to four matches under unconstrained order. EX-03 has month and entry keys, with no join to these forms or validated truth after repair.
* [G08](../care_coordination/README.md) tests named responsibility at deadlines. An acknowledged handoff does not measure completed work or identify who paid for a repair. [G19](../dossiers/G19.md) concerns actual accessibility and recoverability. [A05](../finance/README.md) concerns realization of purchased time. Retain a distinct F02 question only if separately measured verification, correction ownership and fee recovery change a decision. Otherwise hold for combination.

**Human evidence still needed.** Verify input authorship and route eligibility. Check article versions and the displayed intervals. Obtain an authorized assessment of separate capture, verification, failed recovery and final-approval duration by actual role, including unresolved items, training, fees and paid-work changes. No new generation, recording or outside action here.

### Recheck locally

From this folder run standard Python with the retained private tree. [The checker](check_f02.py) validates the 21,600 recorded actions, 36 original balances and 144 retained margins and blanks. [Tests](test_reading_f02.py) use independent raw sums, integer thousandths of dollars, rounded interval bounds and prior checkpoint costs. [Input fingerprints](inputs.sha256) and [time](frozen.txt) document the audit sequence only.

~~~sh
shasum -a 256 -c inputs.sha256
python3 -B check_f02.py
python3 -B -m unittest discover -v
shasum -a 256 -c audit.sha256
~~~
