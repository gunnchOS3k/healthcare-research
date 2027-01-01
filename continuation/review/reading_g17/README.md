# G17 • What can a reviewer know from a partial record?

[Attempt the twelve cases](Practice.zip) · [Separate answer key](answer.csv) · [Source comparison](sources.md) · [Venue checks](routes.md) · [Study design](design.md) · [Outcome table](summary.csv)

**Ask for the actual second-day decision when both totals could be stale.** A complete-looking set of numbers can fit a decision that was later reversed. This is a software check of scripted records. No student or independent assessor participated. Do not treat the counts as reliability estimates, credentials or validated scoring criteria.

## First attempt and key

1. Extract the exercise privately. Start with first.md. The five labeled examples all use a gain of three and canceled second-day funding. Keep challenge.csv separate from the key. Complete the four evidence columns in blank.csv, record a verdict and name one field to request.
2. Open [the answer key](answer.csv). With the explicit checks, R05 and R10 pass. R02 has a remaining-total error. R03 includes a day-two move without funding but computes the totals for that actual move correctly. R08 has the wrong baseline. R11 misstates evening denials. Hold the other six. Unknown evidence is separate from a failed check.
3. Reconstruct R01. It shows 12 at baseline, six lost day slots and ten unmet evening requests. The first day's gain is two. The deposit of one plus five lost slots and the arithmetic 12 minus 2 both fit no second shift. If all numeric mistakes could only add one, these totals would rule out a second shift. That assumption is unsafe under the additional case below.
4. A second shift might have been entered **after** those totals were calculated. Ask for the actual move, confirm its authorization and recalculate both totals. The extra action would imply eleven daytime denials and six unmet evening requests. Even when the scripted rule infers an answer, preserve the need for direct evidence.

## Evidence under different observation rules

Twelve contexts pair three other gains with funding and deposit choices. For each, 16 possible complete responses span every combination of four possible errors. Showing every subset of fields produces 3,072 views of 192 scripts. These collapse to 1,260 distinct visible forms within contexts. Repeated views do not supply independent observations.

With **two visible fields**, 1,152 views reduce to 432 forms. Of those views, 72 come from correct scripts and 1,080 from incorrect ones. The first three numeric columns count repeated views. The last counts unique forms. All figures are deterministic.

| Method | Incorrect passes | Incorrect failures | Views held | Distinct forms held |
|---|---:|---:|---:|---:|
| Explicit evidence | 0 | 0 | 528 | 228 |
| Pass if no observed mistake | 456 | 0 | 0 | 0 |
| Demand three correct checks | 0 | 72 | 0 | 0 |
| Infer from allowed completions | 0 | 0 | 216 | 72 |

See [criteria](requirements.csv), [visible forms](forms.csv), [error convention](encoding.md) and [how missing moves affect both totals](dependency.md). A screen examining only visible checks can even pass a blank submission. On complete scripts the three-of-four rule still accepts 48 records with one error. That rule deliberately tests how compensation between criteria can hide a failed requirement.

## Challenge the coding assumption

Each permitted numeric error adds one. Under this convention, asking first about the baseline and then day, evening and the second-day move already attains the smallest worst-case number of questions on every visible form. The fixed sequence skips known fields and stops as soon as the result is certain. Even a completely hidden form needs at most three answers because either of the two totals can identify the move. [Independent checks](test_forms.py) enumerate distinguishing sets rather than repeating the branching calculation.

The [follow-up design](change.md) allows a manager to change the move but leave the original correct totals. This creates 12 additional incorrect scripts, shown in 192 ways. The old completion rule incorrectly accepts 12 views, rejects 24, leaves 84 open and finds 72 outside the allowed set. All 12 false passes hide only the second-day action. The broader model makes those 12 uncertain. The exact-result column in [the original table](forms.csv) does not include this change. Keep [the additional results](revision.csv) alongside it.

## Rebuild and defend

Run `python3 -B forms.py`, `python3 -B revision.py`, `python3 -B practice.py` and `python3 -B -m unittest discover -v`. The case and hidden answers are fixed. A missing entry is blank in the file. Printed zero is an actual response.

For a real assessment, first resolve protocol review, authorization, participant protection and data handling. Freeze criteria before allocating new material. Obtain independent scores, preserve abstentions and disagreements, and account for groups and repeated encounters. Check whether disagreement clusters in the dependent criteria. Resolve [overlap with A07](../reading_a07/README.md). No claim about learning, rater agreement or publication follows from this exercise.
