# Measuring retention and scheduling practice

[International evidence](evidence.md) · [Curriculum and assessment map](curriculum.md) · [Seven-stage guide](learn.md) · [Practice inputs](results/practice.zip) · [Separate answers](answers.md) · [Frozen design](design.md)

Private teaching work • AI-assisted • 1 January 2027 UTC. The exercises are independent. No country is assigned to a fictional cohort. No actual employees, training sessions, assessment outcomes or staffing effects were observed.

## GH-05 • When an internal transfer changes the comparison

[Definition alignment](results/alignment.csv) · [Exact bounds](results/retention.csv) · [Counts attaining each bound](results/witnesses.csv)

The [US survey](https://bhw.hrsa.gov/sites/default/files/bureau-health-workforce/data-research/nssrn-job-satisfaction-report.pdf#page=7) describes leaving a primary position. The [Canadian methodology](https://www.cihi.ca/sites/default/files/document/nursing-in-canada-2021-meth-notes-en.pdf#page=16) describes a gap in provincial or territorial registration. [English workforce planning guidance](https://www.england.nhs.uk/wp-content/uploads/2020/02/annex-e-technical-guidance-people-20-21.pdf#page=17) measures trust turnover using whole-time equivalents. The [source table](evidence.md) explains why their populations, times and event definitions do not support a ranking.

**Illustrative question.** If a departure from a position can be a transfer within the employer, would the comparison between fictional cohorts s and x still hold? Vary the maximum number of continuous internal transfers among their combined confirmed job exits. Keep unknown statuses unrestricted except where a stated number of x’s unknowns are hypothetically verified as retained.

| Combined transfer cap | x verified retained | Largest s retention | Smallest x retention | Largest s minus x, percentage points | Ordering |
| ---: | ---: | ---: | ---: | ---: | --- |
| 9 | 0 | 86.25% | 87% | −0.75 | s lower |
| 10 | 0 | 87.50% | 87% | +0.50 | Unresolved |
| 10 | 1 | 87.50% | 88% | −0.50 | s lower |
| 14 | 5 | 92.50% | 92% | +0.50 | Unresolved |

Cohort s starts with 80 and has 20 job exits. In the most favorable completion for s, all seven unknowns stayed. Up to nine transfers raise its maximum retained count to 69. A tenth makes 70 possible. Cohort x can retain as few as 87 of 100. The upper contrast first becomes positive at ten transfers. The lower contrast remains −33.75 points, attained with 53 of 80 in s and all 100 in x retained. Neither sign is guaranteed, even though exact equality is impossible in this particular setting.

The thresholds are **conditional findings**. At cap ten, finding one previously unknown member of x continuously retained would restore the ordering. Checking one unresolved record would not guarantee that finding. At cap fourteen even five such findings cannot guarantee the ordering. In the separate y comparison, four favorable x findings are necessary and sufficient with zero transfers. Three allow an exact 90% tie. The minimum refers to the total number of favorable verifications and is unchanged across rows sharing the same cap and cohort.

For each contrast the maximum allocates permissible transfers to the candidate, treats its unknowns as retained and sets x at its lowest permitted count. Reverse those choices to reach the minimum. The two endpoints describe separate possible worlds. The code uses exact ratios before reporting four decimals. The independent enumeration tests actual equality, since a range crossing zero need not contain an attainable tie. These are bounds over counts, with no probabilities attached.

## HE-01 • A shared instructor does not guarantee shared practice

[Minute comparison](results/training.csv) · [All options](results/plans.csv) · [Coverage by role and assessment card](results/coverage.csv) · [Tied options](results/ties.csv)

At baseline, three unique skills need attention. Counting export separately for each role yields four incomplete tasks across six required role tasks. The earlier shared plan closes the gaps in 30 instructor minutes if both roles can participate together. A second schedule tests when they cannot.

| Instructor budget | Shared export possible | First priority | Instructor minutes used | Participant minutes | Incomplete role tasks | Exam-only tasks |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 30 | No | Coverage | 30 | 30 | 1 | 0 |
| 30 | Yes | Coverage | 30 | 38 | 0 | 0 |
| 22 | Yes | Coverage | 18 | 26 | 1 | 1 |
| 22 | Yes | Exam-only gaps | 22 | 22 | 2 | 0 |

**Sharing saves eight instructor minutes only if both roles can attend.** Without overlap the first complete plan needs 38 minutes. At 30, two plans tie. The alphabetical choice covers analyst export and leaves desk export open. The other reverses that allocation. Neither role priority follows from the alphabet. With overlap, each learner still submits a different exercise.

At 22 minutes the coverage rule chooses the analyst audit and both export practices. The desk amendment still appears only on the assessment. Prioritizing exam-only gaps instead teaches both amendment and audit, leaving both export drills open. The [curriculum](curriculum.md) supplies activities and observable checks for each skill. Estimates assume one learner per role and no additional marking time. Actual delivery time, knowledge, skill transfer and fair release decisions require independent assessment.

## Restart and verification

[Prior controls](results/controls.csv) reproduce five workforce and 24 training summaries, both lab copies, 88 original skill rows and four time decisions. [Independent checks](independent.py) enumerate 282,051 count combinations across 204 settings and verify all 192 coverage records, 156 budget choices and 210 tied alternatives. [Ten tests](test_checks.py) include held comparisons, threshold boundaries, card checks, ZIP contents and byte-identical regeneration. [Verification](verification.txt).

Run in this directory with Python 3.10+ and no external packages. Choose an unused output name. The practice ZIP contains only the retained workforce and task fixtures plus three fictional exercise inputs. It has no code, scores or model answers.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
```
