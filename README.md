# Healthcare research portfolio

Six independent studies in healthcare administration and informatics. Each project includes a decision to investigate, an interactive experiment, a step-by-step lesson, runnable code, a working manuscript, a one-page memo, an independent assignment and a separate answer key.

**[Open the offline studio](index.html)** · **[Follow the learning path](LEARN.md)** · **[Download the six editable drafts](manuscripts/Healthcare-research-drafts.docx)**

On GitHub, open the studio file, choose **Download raw file**, and open the saved HTML in a browser. One file includes all six labs, the notebook and downloadable project files. External references and private repository links require a connection. No code or account is needed to begin with the saved copy.

## A first decision

A fictional hospital can investigate adding an intake station or a staffed observation bay. Predict which option would help most, then change the duration setting in **Patient flow**. At 80% of the original observation times, the sign of the average difference changes on a fresh run. Explain which other measure you would want to inspect before spending money.

Choose **Learning guide** for a walkthrough, **Full project** for the files or **Independent kit** to start again with only the assignment and inputs. Choose **Self-check** to try three calculations per lab. Each lesson and draft can be printed separately. Notes stay in your browser profile when supported. Export a private backup before moving files. Never enter patient, employee or confidential placement data.

## Study directory

| Project | Research question | Guide | Blank rebuild | Manuscript | Brief |
| --- | --- | --- | --- | --- | --- |
| [HA-01 · Flow](projects/HA-01/) | Which capacity choice changes with the case mix? | [Learn](projects/HA-01/learn.md) | [Rebuild](projects/HA-01/challenge.md) | [A02](projects/HA-01/A02.md) | [Memo](projects/HA-01/memo.md) |
| [HF-01 · Finance](projects/HF-01/) | Can a higher-return investment be unaffordable? | [Learn](projects/HF-01/learn.md) | [Rebuild](projects/HF-01/challenge.md) | [A05](projects/HF-01/A05.md) | [Memo](projects/HF-01/memo.md) |
| [HW-01 · Workforce](projects/HW-01/) | Can staffing mix reverse an apparent exit pattern? | [Learn](projects/HW-01/learn.md) | [Rebuild](projects/HW-01/challenge.md) | [A04](projects/HW-01/A04.md) | [Memo](projects/HW-01/memo.md) |
| [HQ-05 · Quality](projects/HQ-05/) | Does improvement survive an accuracy audit? | [Learn](projects/HQ-05/learn.md) | [Rebuild](projects/HQ-05/challenge.md) | [QI01](projects/HQ-05/QI01.md) | [Memo](projects/HQ-05/memo.md) |
| [DH-01 · Wearables](projects/DH-01/) | How does data loss change review workload and delay? | [Learn](projects/DH-01/learn.md) | [Rebuild](projects/DH-01/challenge.md) | [F01](projects/DH-01/F01.md) | [Memo](projects/DH-01/memo.md) |
| [PH-01 · Access](projects/PH-01/) | How sensitive is modeled reach to waiting time? | [Learn](projects/PH-01/learn.md) | [Rebuild](projects/PH-01/challenge.md) | [D02](projects/PH-01/D02.md) | [Memo](projects/PH-01/memo.md) |

## Evidence and scope

The [catalog](registry/README.md) preserves 24 programs and 120 projects. Six are reference studies, 114 are planned. Of [50 paper candidates](registry/manuscripts.csv), five have standalone working drafts. The sixth draft, QI01, covers the quality component of G20. G20's broader independent reproduction study is still proposed. See [the exact mapping](registry/cases.csv), [proposed designs](registry/study_designs.csv), [21 annotated sources](registry/sources.csv) and [BibTeX](registry/library.bib).

Five studies use synthetic examples. PH-01 uses public U.S. Census estimates with hypothetical transport scenarios. All are AI-assisted, unreviewed educational work. No clinical validation, personal accomplishment, authorship, affiliation or publication is claimed. Each study needs independent human assessment, literature and correction checks and approval before external use.

- [Career guide](docs/career.md) and [case template](docs/case-template.md) for a personal portfolio.
- [Research plan](docs/research-plan.md) for evidence requirements and later links between projects.
- Keep personal work separate. An invited collaborator can submit a branch with their own question, analysis, disclosures and evidence for review. Keep private notes and identifiable records out of Git.

## Reproduce and maintain

Use Python 3.9 or newer. From the repository root run `python3 scripts/check.py` to check the catalog, downloads, offline bundle and all six studies. Within one project folder run `python3 -B -m unittest discover -v` and then `python3 run.py --output my-results` to regenerate a fresh copy. The original four small pilot tables remain as regression fixtures. The expanded studies use the local run.py files.

Edit the project, registry and studio source files before rebuilding with `python3 scripts/build.py`. Generate a new editable review copy with `python3 scripts/word.py manuscripts/next-review.docx`. Only that optional export needs python-docx. The script refuses to overwrite an existing draft. Preserve human edits separately.
