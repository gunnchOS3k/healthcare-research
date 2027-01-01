# Executive evidence review · 120 private exercises

**Start with the decision that might be misread.** Five worked sheets below separate the practice contrast from the decision the committee is being asked to make. Each is a one-page memo with a three-part speaking order, a challenge and answer, and an exhibit to rebuild. All figures on those five sheets are fictional. No personal work, operating authority, spending, deployment or staff performance has been verified.

## What was checked on 1 January 2027

[Evidence for 120 projects](evidence.csv) · [Review choices](notes.psv) · [Local design](design.md) · [Verification record](verification.txt)

The [executive requirement](../../inputs/handoff/Codex_Healthcare_Continuation.md) at line 50 and gate G11 at line 84 apply to all projects. The earlier [deliverable review](../deliverables/README.md) concerns the registered output. This check examines each assembled memo, board and comparison table directly. It does not rescore the technical studies or decide any acceptance gate.

| Contract element | Observed evidence | Remaining test |
|---|---|---|
| Named decision, alternatives and uncertainty | All 120 boards open with the registered question, reproduce their memo and include a two-row practice contrast. All 240 readings match the cited field and line exactly, including textual statuses. | A study question may be broader than the simulated decision. Ask for the exact action, comparator, population and horizon. The practice pair may have a different budget or outcome from the memo. |
| Costs, operational and distributional effects | All 120 have distinct questions under cost, distribution and next measurement. Thirty memo texts contain an explicit numerical dollar expression. | A currency figure could indicate a ceiling or a receipt. The other 90 may use hours, illustrative units, a ratio, or explicitly state that costs are unknown. Name the resource, who loses it, and the missing price or conversion evidence before claiming cash savings. |
| Reversal and next measurement | The challenge in section 3 of 110 boards refers to “setting”. The ten others use a first-column label. Some memos already contain much stronger objections. | Pair the case-specific question with the decision check in the table. Ask for a setting where the initial choice fails and the first observation that could detect it. |
| Portfolio case, board presentation and simulation label | All 120 have a portfolio prompt with the intended output and no personal attestation. Headers identify 110 synthetic exercises, five aggregate scenarios, four public-definition exercises and one directory audit. | Portfolio evidence still requires a rebuilt exhibit, assistance history, audience review and independent oral defense. The board context matters when a memo is detached. Original Markdown pagination was not assessed. |

The hand-reviewed table gives **one priority per project**. Start with **S** for scope or feasibility risks (43), then **C** for choices that depend on a tradeoff (42), then **R** for the practical test of delivery or redistribution (35). These categories describe review priorities only. Some checks build on limitations already named. `resource_to_price` proposes what to measure, with no implied fee. `memo_currency_example` records the first dollar sign plus number, USD amount or numeric dollar wording found in the memo, including caps and receipts. Empty means no such expression was found. Locations count from one with the CSV header on line one. Paths start at continuation, except the local worked sheets. Import status and value fields as text to retain the original precision and labels.

## Five decisions to rehearse first

| Start here | Why the extra sheet matters |
|---|---|
| [AI-02 · Wait or buy earlier checks?](AI-02.html) | The board opens with readmission, while the [protocol](../../forecast/protocol.md) defines a repeat administrative record. Its future flag cannot be used at departure. In the separate weekly replay the 590 linked results suggest the opposite winner from the 700 completed results. With only the pooled count, waiting 14 days resolves the sign without 30 additional checks. Neither delay nor reviewer time has a verified price. |
| [SC-02 · Which supplier plan is funded?](SC-02.html) | The practice pair shows six shortage days falling to three. The [same two rows](../../labs/SC-02/comparison.csv) show the proposed split exceeds the allowance by $80. Shared disruption erases the gain. The source is a generic inventory exercise. |
| [SC-05 · When does one cent matter?](SC-05.html) | The [order audit](orders.csv) checks all 12 original rows and adds two whole-cent fee levels. Holding demand fixed, $11 divided by 16 light lots allows 68.75¢ per lot. At 69¢ the original mix exceeds the cap by four cents. Replacing one light B keeps the new bill at $1,494.35 and increases packaging by 250 g. This is a hypothetical surcharge. The [annual joint study](../reading_g11/README.md) has a separate budget and horizon. |
| [HF-05 · Which budget supports the guarantee?](HF-05.html) | The $500 practice rows and $800 memo each lose two visits, from five to three and eight to six respectively. District A loses four at $800, with B and C each gaining one. Even $2,200 cannot fit two everywhere with only ten service hours. |
| [HE-01 · Whose practice is missing?](HE-01.html) | A 20-minute ceiling funds an 18-minute winner. An alternative uses 20 and shifts the gap to the other role. The [separate attendance test](../retention_training/README.md) changes the minimum for full coverage from 30 to 38 instructor minutes when the two roles cannot share Export. Neither total establishes competence. |

**Practice without cues.** Open the original memo and the two comparison rows first. Hide the worked sheet. Take one minute to name the decision, reject an infeasible alternative, state who bears the loss, and identify the first quantity to verify. Reopen the sheet and defend one change under the same denominator. Preserve the rebuilt exhibit, date and assistance separately from this supplied example. For the other 115, use the cited board and the decision check as a challenge rather than an answer key. A person must still assess the work and any attribution. No audience testing or professional endorsement is recorded.

## Local replay

From this folder in the intact private tree, standard Python runs the review and regenerates only the two tables and five standalone sheets.

```sh
python3 -B review_board.py
python3 -B -m unittest discover -v
```

The [tests](test_board_review.py) read the original sources without importing study solvers. They check the input anchors and row pairs, reject altered labels and numbers, rebuild cash and time constraints, and reconstruct the linked-label interval by dynamic programming over possible positive counts. The late comparison uses the [retained batches](../label_uncertainty/results/checks.csv) and independently checks their feasible counts and attainable endpoints. It does not retest batch optimality. The [Chrome check](browser.cjs) can be rerun with the local Playwright configuration. Professional review, source permissions and release remain separate decisions.
