# Healthcare research | Codex handoff

**27 December 2026 • private working materials**

Open Codex_Healthcare_Continuation.md first. It is the assignment for the existing research workspace. Keep the kit outside any publicly synced directory. The attached records are a planning snapshot for gunnchOS3k/healthcare-research, commit 9597141ce32c8f0aab545a1689c85c310b323ff9. They do not replace live work, grant approval, schedule background jobs or contain the full repository.

## Message for the existing Codex conversation

> Apply the attached Codex_Healthcare_Continuation.md as the standing assignment. Read the kit privately and reconcile it with the live research registry. Execute eligible work now, including upgrades to existing drafts alongside projects 19–24. Continue across batches through all 120 projects, 50 paper candidates and every track. Check journal rules before drafting. Keep new work private, record each verified result and resume from the last checkpoint. Move past individual blockers and report the precise evidence or human decision still needed. Do not post, submit, contact others or spend money.

## Use the files

- control/projects_120.csv preserves the first 18 projects and proposes a working order for the other 102. Each group of six can be reordered. Six IDs have independent portfolio outputs without a current paper link.
- control/papers_50.csv gives every candidate a distinct next scientific test, possible sources of bias, overlap review, two prospective venues and direct URLs. A topical match does not confirm eligibility. Read the live instructions for the exact article type, including any restrictions on earlier versions and AI. Apply each venue’s rules independently.
- control/outlets.csv lists 19 possible publication, presentation or practitioner outlets. Some links establish scope only. Examples of prior conference calls do not imply open submissions.
- control/draft_inventory_18.csv identifies all 18 existing Markdown drafts with their original digest, role, source category and evidence task. G20 is a full candidate. QI01 is its existing component.
- control/source_review_55.csv records the state of verification for the original reading list. Fifty-four records state their correction status was not independently checked. The other reports a CDC revision and leaves further checks open. Recheck all 55 and expand according to the research questions.
- control/tracks.csv tracks the four research environments and work across them. Use the templates to record new evidence in a private folder.
- Use the separate fillable guide for Jordan’s ranking. No personal notes, identity documents, patient data or workplace records belong in the repository.

## Check your copy

From the unpacked kit run these read-only commands with Python 3.9 or newer. Replace the example path with the existing checkout, preferably an isolated copy at the baseline revision. The checks do not run repository code or download data.

    python3 checks/verify.py
    python3 checks/verify.py /path/to/healthcare-research
    python3 checks/recheck.py /path/to/healthcare-research

The first checks the supplied catalog. The second also compares the live catalog IDs, draft content and mappings to the original baseline. A changed draft is a reason to inspect the newer work and retain it. Never reset the workspace to restore an old digest. The third independently calculates selected numerical results from the original local inputs and compares them to saved tables. A later revision can legitimately differ. Use the original tests separately for full live verification.

## Two numerical checks completed during preparation

**A05, five-year finance.** The cross-check agreed on both net present values, feasibility and the winning choice in all 252 stored settings. A new illustrative sensitivity changes only first-year purchase adoption in the higher-capital scenario. At 20% uptake, buying returns $16,716.22 against $18,610.60 for subscribing. At 30%, buying returns $21,430.51. The decision changes near 24.02% within this fictional model. This makes a useful exercise for Jordan to defend and rebuild. These are deterministic examples, with no real procurement recommendation.

**D01, digital access.** The cross-check recovered 201 populated tracts from 206 records. It matched the leading tract, household sum and three overlap counts in each of 27 comparison rows. Just four tracts remained in the top ten across all three joint sensitivity views. A new exploratory test excluding areas under 500 households retained six of the original ten with regional benchmarks fixed. This cutoff is illustrative. Excluding small areas may hide real needs. Test survey uncertainty and other criteria before interpreting priorities.

See checks/baseline.txt for the recorded output. Both are automated checks using stored inputs. Neither reacquired the primary data independently, covered the full repository, measured clinical effects or satisfied human review. The upstream 156 tests and 74 output files remain historical reports for full rerun in the live workspace.
