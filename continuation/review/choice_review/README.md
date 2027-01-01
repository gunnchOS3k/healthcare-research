# What appears complete, and what evidence remains?

**[Open the offline sharing rehearsal](results/choice.html)** · [Specialist questions and appeal workflow](review.md) · [Seven-stage guide](learn.md) · [Practice inputs only](results/practice.zip) · [Separate answers](answers.md)

Private administrative exercises • 1 January 2027 UTC • AI-assisted. Every phrase, notice, choice history and job is fictional. This exercise makes no product classification or legal, clinical or regulatory determination. It supplies no real permission and has no external recipients.

## HP-02 • Matching words can hide different audiences

[Claim inventory](results/inventory.csv) · [Evidence checklist with candidate source IDs](results/checklist.csv) · [Pooling comparison](results/claims.csv)

The row-level checklist asks 22 questions across nine phrases. With the available tags and no missing source, six rows have eight unresolved prompts. Pooling items that use the same wording cuts the visible gap count to four. **Four gaps disappear without any new evidence.** Three previously incomplete claims now appear complete.

| Allowed source | Visible gaps | Gaps hidden by pooling | Rows appearing complete only after borrowing |
| --- | ---: | ---: | ---: |
| Same row | 8 | 0 | 0 |
| Same wording | 4 | 4 | 3 |
| Same screen | 4 | 4 | 3 |
| Whole set | 0 | 8 | 6 |

The log phrase in row 2 adds “exactly” to row 1. Its own record has no accuracy tag. Matching by wording can borrow one from row 3, where the audience is a team. Row 3 still lacks its audience record. A common tag cannot establish relevance or performance. The two equal totals in the middle rows are specific to this fixture. See [review questions](review.md). The absent control removes a source row’s attachments only. The phrase remains under review.

## HP-03 • A receipt is distinct from a review slot

[Capacity comparison](results/appeals.csv) · [Case-level routing](results/appeal_log.csv) · [Rubric and escalation workflow](review.md)

Restore known explanations, add a telephone option, and give the desk three web, three phone and five review slots. Compare case order taking phone first with maximizing receipts and then receipts among phone-only cases. Intake uses reachable channels and IDs. It never uses whether a reason is present.

| Intake rule | Receipts | Phone-only receipts | Assigned review slots | Clarification queue |
| --- | ---: | ---: | ---: | ---: |
| Phone first | 5 | 2 | 5 | 0 |
| Protect phone-only access | 5 | 3 | 4 | 1 |

The switch gives f a receipt in place of d. Case f lacks a recorded explanation and needs clarification. Case d could use web, but the notice lists only phone. A spare web slot cannot help d under this fixed channel list. Phone-only review assignments stay at two. Neither rule resolves the two missing reasons on f and h, including cases with no receipt. No hearing, successful contact or fairness judgment is implied. Use the table to distinguish a missing channel, outage, capacity gap and reason gap before choosing a response.

## HP-05 • Does a new allow revive an old job?

[Practice choice and compare fixed jobs](results/choice.html) · [Sharing comparison](results/sharing.csv) · [Propagation trace](results/jobs.csv) · [Recipient totals](results/recipient_summary.csv) · [Copy follow-up log](results/copies.csv)

With live checks, current permission allows three sends and two uses. Requiring one uninterrupted permission period allows two sends and one use. Both show zero actions without a live allow. Only the second rule blocks job 7 across the withdrawal.

Case C allows at minute 3. Job 7 queues at 4. C withdraws at 12 and allows again at 22. The proposed send at 23 and use at 24 have live permission in a **different** period. The current rule accepts both. The continuous rule retains the original queue time, detects the interruption and blocks the send. A fresh job would be needed under this exercise rule. This is a policy comparison, with no conclusion about what permission would suffice outside the exercise.

Timing remains important. With five-minute send and use delays, both rules permit two sends and two uses while the live choice does not allow them. The queue is live throughout this extension. The earlier uniformly delayed control used a delayed queue as well. Report the two experiments separately. The trace labels each visible allow with the minute its period began. Proposed timestamps remain visible on blocked steps.

**Acknowledgment does not establish deletion.** With live current checks, jobs 1 and 3 have follow-ups at minute 12. Job 7 has a follow-up at 23 because a prior withdrawal interrupted its permission before the copy was sent. At a ten-minute acknowledgment delay, two are acknowledged by minute 30 and one remains pending until 33. With no acknowledgment all three remain pending. The ledger does not feed back into execution.

The practice screen has two independent areas. First, rehearse an optional choice, send a fictional copy and withdraw. A later allow does not restore the old job or dismiss an outstanding follow-up. Each button action advances the fictional clock. The separate viewer compares fixed records only. Reset clears the rehearsal. Reload starts a new session. No data is sent or saved.

## Rebuild and limits

[Design](design.md) and [input hashes](inputs.sha256) preceded the new calculations. The [control reconstruction](results/controls.csv) matched 27 prior summaries, 240 trace rows and 27 lab rows. [Alternative checks](independent.py) verify 1,760 checklist prompts, 60 appeal settings, 180 job paths and 204 copy entries. [Nine tests](test_review.py) cover time boundaries, channel capacity, independence from hidden reasons, archive contents and byte-identical regeneration. [Verification record](verification.txt).

[Offline Chrome checks](browser.log) cover keyboard decline, withdrawal, renewed choice, pending notices, acknowledgment, reset and reload. All 720 fixed policy cards were compared to the tables at 1200 pixels, 320 pixels and 320 pixels with doubled base text. No nonlocal request was observed. No assistive technology or participants were tested.

Use Python 3.10+ with the standard library, from here. The last command is optional and needs local Chrome and Playwright available to Node. The original run required approval for an isolated offline browser process. Choose an unused folder for each retained rebuild.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
node browser.cjs
```

Remaining needs include independent source appraisal, approved testing of communication and appeal access, actual queue and update latencies, copy inventories, recipient follow-up processes, purpose boundaries and human review of comprehension and accessibility. These simulations cannot establish permission, security, service effectiveness or learner mastery.
