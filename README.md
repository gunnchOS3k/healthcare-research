# Healthcare research portfolio

A private workspace for exploring healthcare administration, informatics and applied research. Start with a decision, change one assumption, and explain what would make you choose differently.

**[Open the portfolio file](index.html)** · [Project catalog](registry/projects.csv) · [Manuscript ideas](registry/manuscripts.csv) · [Career guide](docs/career.md)

On GitHub, open `index.html`, select **Download raw file**, then open the saved file in a browser. No installation, login or internet connection is needed after download. The simulation, investment calculator, guides and data downloads are inside the file. External references open online.

## Your first 20 minutes

1. **Predict.** A fictional unit can add a third intake station or a seventh staffed bay. What would you investigate first, and what result might change your mind?
2. **Compare.** Try usual arrivals and a surge. Change the mix of visits from 30–90 to 15–45 minutes in a bay. Explain the reversal in plain language.
3. **Write.** Use *Write my recommendation*. Include one number, one limitation and one fact you would request before spending money. Save it to your notebook.
4. **Challenge.** Read the [director's memo](projects/HA-01/memo.md). How could a shorter line at intake move the wait elsewhere? Find a day when the average winner lost using the [guided exercise](projects/HA-01/learn.md).

The notebook saves to this browser profile when supported. Export a backup before moving the file or changing browsers. Keep backups, reflections and personal working files outside Git. Anyone with access to the same browser profile may see saved notes.

## Six starting cases

| Case | Decision to defend | Material available |
| --- | --- | --- |
| [HA-01 · Flow](projects/HA-01/) | Which resource reduces total waiting? | Two-stage simulation, paired experiments, learning guide, memo and [A02 draft](projects/HA-01/A02.md) |
| [HF-01 · Finance](projects/HF-01/) | Can the hospital afford the highest-return option? | Five-year calculator, seven scenarios, exercises, memo and [A05 protocol](projects/HF-01/A05.md) |
| [HW-01 · Workforce](projects/HW-01/) | Does turnover tell the same story within each unit? | Synthetic cohorts, nonresponse bounds and A04 study outline |
| [HQ-05 · Quality](projects/HQ-05/) | Can documentation improve without slowing the process? | Two test cycles, balancing measure and improvement brief |
| [DH-01 · Wearables](projects/DH-01/) | How much delay does a review team accept by batching? | Synthetic packet trace, missingness rules and F01 study outline |
| [PH-01 · Access](projects/PH-01/) | What can household vehicle availability tell us about access? | Four verified Census geographies, count uncertainty and D02 study outline |

## What exists

The [24-program catalog](registry/README.md) preserves 120 project IDs, including two reference models, four pilots and 114 plans. The 50 manuscript ideas include one exploratory working draft, four preliminary protocols or outlines and 45 candidates. Each has a [proposed design, evidence needs and limitation](registry/study_designs.csv). Compare possible overlaps before starting another paper. The [14-source reading list](registry/sources.csv) and [BibTeX library](registry/library.bib) begin the evidence review.

These AI-assisted examples use invented data except for the public household estimates in PH-01. No individual work, institutional affiliation, clinical validation, completed scientific review, publication or authorship is claimed. Participation and pace are up to the learner.

## Working together

- Use [the career guide](docs/career.md) to choose a path and [the case template](docs/case-template.md) to document an independent contribution.
- Follow [the research plan](docs/research-plan.md) for evidence checks, scope and sequencing. The integrated hospital model and four larger environments are planned.
- The owner can invite a collaborator to [gunnchOS3k/healthcare-research](https://github.com/gunnchOS3k/healthcare-research) once their account is ready. Make the first contribution a small branch with the learner's own question, analysis and limitations. Review it together before merging.
- Keep drafts private. Exclude identifiable or confidential records, workplace exports and unpublished material from third parties. Review data use, study design, authorship and disclosure before sharing externally.

## Reproduction

From the repository root, use Python 3.9 or later with its standard library. Check the saved results first. Only run the rebuild commands if you intend to replace the reference outputs.

```sh
python3 scripts/check.py
```

```sh
python3 projects/HA-01/run.py
python3 projects/HF-01/run.py
python3 scripts/pilots.py
python3 scripts/build.py
python3 scripts/check.py
```

Edit the source in `studio/`, the registry and project folders. Rebuild `index.html` after changes. The browser switches among precomputed HA-01 experiments. The finance calculator recalculates locally. Reference checks establish repeatability under the supplied assumptions. Independent human reproduction is still open.
