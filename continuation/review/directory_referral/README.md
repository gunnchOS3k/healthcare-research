# PH-03 and CP-04 • Verification and follow-up capacity

Private exploratory exercises • 1 January 2027 UTC • AI-assisted, awaiting independent human review

**Keep the two evidence sources separate.** PH-03 asks how much field-check work would be needed to document five dated directory entries. CP-04 tests ten invented requests against nine invented units. The two files share no organization mapping. No source was revisited, no new field was verified, no person was contacted and no service use was observed.

## PH-03 • How many entries could five checks document?

The [dated page review](../../community/directory.csv) and [field codes](../../community/codes.csv) preserve one reader's assessment on 27 December 2026. None of the five reviewed pages had an explicit language field under the retained coding. No page had all three required fields, even if ambiguous wording counted as present. Missing page information cannot establish absence of services. The audit date gives no publisher update date or independent assurance of currency.

The illustrative rule lets the reviewer reuse prior positive codes through day 30. Under strict coding, ambiguous fields require review. Generous coding carries them forward. A masked or expired date forces all three fields per page back into review. A hypothetical check can resolve one field, including documenting a negative answer. The outcome is a complete record for further review. A resolved negative value could rule a service out.

| Prior coding available | Fields needing checks | Most pages documented with five checks | Guaranteed if one attempt fails | Minimum checks for both regions | Minimum for both despite one failure |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strict, five or 30 days old | 11 | 2 | 1 | 4 | 9 |
| Generous, five or 30 days old | 8 | 3 | 2 | 2 | 6 |
| Age 31 days or date hidden | 15 | 1 | 0 | 6 | 12 |

Every page lacks at least one field. To maximize the number fully documented, pay for the shortest complete field lists first. One failed check can invalidate one newly documented page. Preserving at least one in each region under such a failure requires two complete pages per region. Under strict coding the cheapest two in Chicago need five checks and two in Indiana need four. The [directory scenarios](results/directory.csv) enumerate all page subsets and budgets through 15. The named page bundles are alphabetical tie-break examples. The regional minima are separate objectives. Dates later in January are hypothetical clock advances. These results measure verification workload and do not identify stale providers.

## CP-04 • Where the handoff stops

All requests enter at work minute zero. A single worker spends 20 minutes per stale unit reviewed and ten per dispatched contact. The age limit is 30 days. A successful review refreshes a fictional record's age, leaving its reply, owner and other fields unchanged. Exact age-group and language compatibility is mandatory. A fallback uses one shared token. Ready tasks are served oldest first, then by numeric case ID. A recorded reply, even a refusal, establishes receipt in the fixture. Only a yes naming an accepting desk establishes ownership.

The main comparison uses five backup tokens and 480 work minutes. Each column counts distinct requests out of ten. A review of B was deliberately included as an adverse test because its refreshed record still refuses the request.

| Review and owner rule | Sent | Reply received | Named acceptance | Possible completions under added assumptions | Worker minutes, entire batch |
| --- | ---: | ---: | ---: | ---: | ---: |
| None | 9 | 8 | 5 | 0–3 | 90 |
| B | 10 | 8 | 4 | 0–3 | 120 |
| D | 10 | 8 | 6 | 0–4 | 120 |
| B and D | 10 | 8 | 6 | 0–4 | 150 |
| D review fails | 9 | 8 | 5 | 0–3 | 110 |
| D, with an invented owner at E | 10 | 8 | 8 | 0–5 | 120 |

**Actual successful completion is unknown in every row.** The mathematical lower bound is zero. For the hypothetical upper bound allow a completion only after 60 minutes from named acceptance, with capacity for one per distinct desk. Counting eligible desks gives an attainable maximum if every such desk can close one case. Dropping the desk limit raises D's upper count from four to six. Dropping both additional restrictions leaves at most the number with a named owner under this modeled pathway. The underlying records contain no completion, attendance, refusal of service by a recipient or clinical outcome data.

With D refreshed, increasing backup tokens from five to ten allows Q3 a second attempt and raises named acceptances from six to seven. Q3 and Q4 share desk3, so the capped ceiling remains four. Reversing initial case priority with five tokens also gives seven acceptances but changes the case mix. At minute 120 the primary D review has ten cases sent, three replies, one named acceptance and no eligible completion under the 60-minute rule.

The [comparison table](results/comparison.csv) has 160 cutoff rows with controls first. The [dispatch ledger](results/dispatch.csv) contains 640 synthetic events over 80 batches. Attempt counts may exceed case counts. At each cutoff unsent, sent with no reply, replied without a named accepting owner, and named acceptances sum to ten. A case awaiting a second reply after a first refusal stays in the third group. Batch time and blocked backup IDs describe the whole run. Neither cumulative case counts nor repeated cutoffs may be added together.

## Rebuild and remaining review

The [design](design.md) and [input digest](inputs.sha256) preceded these calculations. From this folder use Python 3.10+ and the standard library. The default commands make no external connections.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B control.py
python3 -B study.py
python3 -B independent.py
python3 -B -m unittest discover -v
```

The [historical check](control.py) reproduced 12 PH-03 comparisons, six CP-04 summaries, 60 case traces and both practice copies. The earlier 30-day fallback reached seven timely owners at 480 minutes with no shared dispatch constraint. Comparing it directly with this new queue changes several assumptions. The [independent calculation](independent.py) separately sorts field costs and walks the synthetic clock minute by minute. [Eight tests](test_study.py) include a byte-identical rebuild in a temporary directory. Use `python3 -B study.py --new repeat` for an additional retained local copy. See the [run log](verification.txt), [lesson](lesson.md) and [separate key](key.md).

Open issues include independent second-reader agreement on the same historical content, actual publisher update dates, verified service facts, operational review time, fallback staffing, handling of missing information and evidence of completed referrals. The small convenience sample and invented cases support no population rates or causal effects. Any new verification or linkage requires separate authority. [D03](../dossiers/D03.md) and [G16](../dossiers/G16.md) remain distinct review candidates pending human checks. No manuscript changes or dissemination.
