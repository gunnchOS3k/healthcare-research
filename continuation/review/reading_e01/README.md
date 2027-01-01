# E01 • Can we still correct a shared summary?

**A four-position minute summary supports every whole-minute exclusion in this example. Without local detail it resolves only 28 of the 136 possible contiguous exclusions.** A report can look unchanged even when its permission period has changed. The decision must account for how precise a change may be and how long its supporting observations remain available.

Private engineering exercise • 1 January 2027 UTC • fictional logger L1. [Venue checks](routes.md) · [Evidence and limits](sources.md) · [Original task](../../permissions/HG-02/challenge.md) · [Input positions](../../permissions/HG-02/inputs/motion.csv) · [Pre-run design](design.md) · [Follow-up design](extension.md)

## Trace the decision

There are four minutes with four scheduled positions apiece. Ten readings sum to 66, giving a mean of 6.6 degrees per second. A zero counts. A blank does not. The initial grant in this exercise covers all scheduled positions. A later instruction removes one interval from **future** reports. Every interval begins at a numbered position and stops just before its second endpoint. Requests are alternatives on fresh copies.

1. **Logger.** Send one row per block with a block number, observed count and sum. The block width is agreed beforehand. Keep a specified number of recent minutes locally. Exclude the requested interval before reading any retained detail.
2. **Recipient.** Keep disjoint blocks and remove covered blocks. A partial block needs an amendment based on every still-allowed position in that block. A previously empty block stays empty. An incomplete reconstruction puts the entire report on hold.
3. **Report cache.** Invalidate its old scope. Release a new count and weighted mean only after coverage and totals reconcile. An empty population has count zero and no mean. A held report has neither. The comparison in which the cache remains visible fails the scope rule on every request. In **21 of 136** the old count and mean happen to be right, because all removed positions are among six contiguous blanks. Agreement cannot prove that the change reached the report.

[All 3,400 fixed cases](results/intervals.csv) · [Counts](results/counts.csv) · [Choices](results/choices.csv). Reference fields are for the audit only. Outcomes on hold remain blank even when the audit knows the answer. A successful empty report counts as resolved.

| Local history at change | Resolved with width 4, all 136 | Resolved with width 4, 10 whole-minute requests | Best feasible uniform width for all 136 | Worst exchange at that width |
|---|---:|---:|---:|---:|
| None | 28 | 10 | 1 | 498 B |
| Last minute | 28 | 10 | 1 | 498 B |
| Last two minutes | 55 | 10 | 1 | 498 B |
| Last three minutes | 91 | 10 | 1 | 498 B |
| All four minutes | 136 | 10 | 16 | 73 B |

The choice minimizes worst body bytes among five tested uniform widths meeting every request. Width 1 reveals individual values and missingness. If individual slots cannot be transmitted initially, no fixed width meets all 136 until all four minutes are available locally. With whole-minute changes alone and no local detail, width 4 meets all ten with at most 130 B. Narrowing what can be requested would require separate authorization.

## Does every block need the same width?

The [second comparison](mixed.csv) was designed after seeing the table. Suppose the sender can anticipate which detail will expire. Send one slot per expiring position and pool all others in one last block. With three minutes correctly anticipated, this sends **four** individual positions instead of sixteen, resolves all 136, and uses at most **193 B** versus 498 B. Six requests leave a one-slot replacement. Initial aggregation cannot guarantee concealment of individual data, especially across successive versions.

**A late request changes the decision.** Plan for three minutes but retain only two and just 55 of 136 resolve. Planning for two instead sends eight individual positions and resolves all 136 at two minutes, with worst exchange 313 B. There is no estimated likelihood of these requests. The same stream and overlapping intervals generate all counts. Never count the two comparisons as independent observations.

The mixed plan needs the change time or a dependable retention floor in advance. For arbitrary values under the stated repair rule, an expired slot inside a larger nonempty block can be needed when a different slot in that block is removed. Tests check the resulting minimum singleton count over 32,768 contiguous partitions. The bound depends on these assumptions. It does not characterize every possible encoding.

## Controls and public check

[Control matches](results/controls.csv) · [Body accounting](results/sizes.csv) · [Published rate check](results/published.csv). Both earlier views match on the same 15 task settings. The [budget study](../retention/README.md) matches on 99 settings and 396 packet decisions. Its raw single-array body is 743 B. Four minute means with counts cost 140 B together or 143 B in four arrays. The new block-number, count and sum format has a different schema. Its initial width-4 body is 123 B, before a request or replacement.

[Pielka et al., Table 5](https://www.mdpi.com/1424-8220/22/24/9866) report lower P1 than P26 data rates. The printed means yield reductions of 91.60% on Ethernet and 91.53% on Wi-Fi. The printed Wi-Fi reduction is 91.52%, compatible with rounding of the inputs. The [frequency conflict](sources.md) remains unresolved. These frame measurements cannot calibrate our compact JSON body sizes.

[Earlier choice study](../choice_review/README.md) covers a new permission following a withdrawal and queued work. This exercise addresses a previously delivered summary. It assumes immediate accurate propagation and one report cache. It omits retries, protocol overhead, losses, backup copies, storage and timing costs, peak fidelity, multiple requests and review of real permissions. No claim of erasure, confidentiality, device performance, compliance or field validation follows. Independently verify permissible granularity, the authorized purpose, retention and recipient inventory before considering a different setting. Reassess overlap with E02 and HP-05.

## Learner problem

1. Rebuild minute counts and sums by hand. Which minute is empty? Which contains four zeros?
2. With width 4 and no retained details, compare excluding [10,11) and [12,13). Find the correct mean in each and decide what can be released.
3. Exchange the first two positions while keeping their minute sum unchanged. Exclude [0,1). Why does a block without the raw detail fail?
4. With no archive, list every boundary that may safely split this trace into permitted and excluded parts under the rule. Count pairs. Explain the risk of treating numerical agreement as evidence of correct scope.
5. Choose a plan if three minutes were expected, two may remain, and individual-slot messages are forbidden. Explain what evidence a reviewer would still need.

[Worked answer](answers.md) · [Test record](checks.txt)

## Verify offline

From this folder use Python 3 and fresh names. The two design freezes precede their respective calculations. Replays check the recorded earlier inputs and keep them read-only. The mixed check also validates the original fixed output hashes. The independent tests use a second interval calculation, literal wire lengths, exact fractions, a boundary count, a counterexample and full byte comparison.

```sh
shasum -a 256 -c proof.sha256
shasum -a 256 -c inputs.sha256
shasum -a 256 -c extension.sha256
python3 -B -m unittest discover -v
python3 -B replay.py fresh
diff -r results fresh
python3 -B split.py fresh.csv
cmp mixed.csv fresh.csv
```
