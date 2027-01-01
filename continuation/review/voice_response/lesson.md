# Seven-stage practice • Three independent decisions

Record each project separately. Keep the [answer key](key.md) closed until stage five. All examples are fictional. The [dashboard](results/dashboard.html) works offline.

## 1. Predict before running

* PE-01. Would resolving the largest number of missing answers in one cell also tighten the equal-unit gap most?
* PE-04. Does completing a follow-up erase the original late response?
* HS-05. Could a one-week reporting lag make some incidents impossible to review in time even with unlimited slots?

## 2. Inspect the inputs

* [Survey](../../outcomes/PE-01/inputs/survey.csv). Sum both waves within site and unit. Check favorable ≤ returned ≤ invited. A East has 128 favorable answers from 140 returns among 160 invitations.
* [Complaints](../../escalation/PE-04/inputs/complaints.csv). Write down opened plus budget for Q02 and Q03. A case can have a follow-up only after a late response.
* [Board data](../../escalation/HS-05/inputs/). Divide each valid backlog by its same-week volume and multiply by 100. Treat S5 week three and S8 week three separately as missing or invalid. Set the context labels aside until scoring.

## 3. Rebuild a hand example

* PE-01. Under equal units, one resolved A East answer removes 50/160 = 0.3125 points of width. Calculate the corresponding A West and B West amounts. Which 100 answers could remove the most width?
* PE-04. With local routing and no opening delay, Q01 occupies agent A until minute 45. Q02 requires 45 minutes next. When is its reply late? Add the follow-up task and compare with the extended deadline.
* HS-05. At week four a rate trigger can come from a one-week 16 or three valid values of 12 or more. List S2, S6 and S7 values and rank the three simultaneous signals by peak.

## 4. Use a controlled dashboard contrast

* Survey. Both, Equal, 100 checks. Change most_missing to max_width. Record the two widths and unresolved units.
* Complaints. Unit, A starts 0, transfer 0, FIFO. Change the window from 60 to 90. Then try central, 120, 0, 60 and change only queue discipline.
* Board. Rate, either, one slot and oldest. Compare lag 0 with 1. Then hold two slots and zero lag while changing priority. Inspect the week-six log.

## 5. Reconstruct independently

Use only the source files and [design](design.md) in a fresh private workspace. For PE-01 implement both scoring denominators and compute interval widths before learning any answers. For PE-04 reconstruct both workers' availability from a blank clock. For HS-05 separate release, pending, review and retrospective scoring. Preserve original identifiers and invalid inputs. Do not import the reference implementations. Save the result and discrepancies before consulting the key.

## 6. Try a failed assumption

* PE-01. Repeat with pooled invitation weights. Explain whether the choice between cells still matters.
* PE-04. Give two tasks release zero, duration 20 each, deadlines 19 and 20. Compare FIFO in that order with serving a still-feasible task first.
* HS-05. Consider an episode lasting only week eight. What happens if its only signal is released one week later? Separate unreviewed from in-transit work.

## 7. Defend the decision

Explain why survey width cannot determine whose voice matters most, why administrative completion is insufficient evidence of resolution, and why counting board flags as completed reviews overstates what a limited agenda can accomplish. State the denominator, one adverse or null finding and one external validation requirement for each study. Record any uncertainty. Completing this exercise does not attest to human proficiency or approval.
