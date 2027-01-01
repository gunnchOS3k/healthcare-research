# C04 • What the primary sources can and cannot measure

Targeted checks, 1 January 2027 UTC. All quantities refer to the named sources only. No source signals, participants, rates or thresholds entered WR-04.

## Stronger direct evidence

**Cannanure, Chen and Mankoff.** [Twist ’n’ Knock, Graphics Interface 2016](https://graphicsinterface.org/wp-content/uploads/gi2016-24.pdf#page=4), proceedings p. 192, §§4–4.3 and Table 1. The proceeding's table was also checked visually. The authors combined a wrist twist with knocking. The structured evaluation used three training, three validation and five test participants. Its reported 93% recall on attempted combined gestures differs from the separate field assessment of unintended triggers. Eleven participants wore the watch for two hours each without assigned gestures. The stated field exposure is 22 hours. The two combined-gesture false detections came from the same person. Do not infer their cause or assume 22 independent subjects.

| Check on the field exposure | Derived count per hour | Comparison with printed rate |
| --- | ---: | --- |
| Combined gesture, 2 / 22 | 0.0909 | Compatible with 0.1 to one decimal |
| Knocking, 264 / 22 | 12 | Matches |
| Tapping, 2,559 / 22 | 116.3182 | Printed 51 differs |

The text and table both show 2,559 and 51 per hour. Rounding the simple quotient cannot explain the difference. Keep the tapping rate unresolved pending verification of the actual denominator, weighting, counts and any correction. Do not replace a published estimate with the diagnostic quotient. Range, body support, familiarity and surface conditions can matter. This study does not supply the sensitivity or accessibility of a low-amplitude confirmation channel.

**Negulescu, Ruiz and Lank.** [MobileHCI 2012, pp. 147–150, DOI 10.1145/2371574.2371598](https://www.ruizlab.org/publications/a-recognition-safety-net-bi-level-threshold-recognition-for-mobile-motion-gestures/), [author copy](https://www.ruizlab.org/wp-content/uploads/2023/06/A-recognition-safety-net-bi-level-threshold-recognition-for-mobile-motion-gestures.pdf#page=3), Figure 2 and Results around Figure 3. The technique accepts a strong match or two consecutive weaker matches. Each reported pathway share refers to successful recognitions. They give 65% by the two weaker matches, 9% by a strong match after a weak one and 26% directly. A session with no reported false positives cannot substitute for unconstrained idle exposure. Repeat-based acceptance already has direct precedent. The proposed confirmation here is a separate affirmative input, only a modeled dependency. A second threshold crossing is a sensor observation and cannot supply an independent declaration of intent.

## Selected lead and design reference

**Olsen, Wallace, Lewis, Gubler, Coleman, Davis and George.** [IOP article, DOI 10.1088/1741-2552/aed2e0](https://iopscience.iop.org/article/10.1088/1741-2552/aed2e0), [journal listing](https://iopscience.iop.org/journal/1741-2552/acceptedmanuscripts/1), [PMID 43233514](https://pubmed.ncbi.nlm.nih.gov/43233514/). Publisher-indexed accepted-manuscript record dated 23 December 2026, abstract Approach and Main Results. Direct PubMed and article opening were inaccessible in this check. The available IOP record compares wrist and forearm locations and three electrode diameters. Reported classifier performance varies with location, size and classifier. Exclude this work as a calibration of a second confirmation, motion window or idle rate. The indexed accepted-version notice indicates CC BY 4.0. Recheck the final record, version date, license and third-party exceptions before reuse.

W3C WCAG 2.2 [Motion Actuation, 2.5.4](https://www.w3.org/WAI/WCAG22/Understanding/motion-actuation.html), criterion, Intent and exceptions. Where applicable, make the same function available through a user interface component and allow motion response to be disabled. The criterion has exceptions. [Keyboard, 2.1.1](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html) supports testing an alternate input path. A mandatory prompt after a gesture cannot serve somebody who never triggers that prompt. The [existing local rehearsal](../movement_tasks/prototype.html) includes cancellation and a separate button activity. Neither that prototype nor this arithmetic check establishes compliance, usability or assistive technology support.

## Search and limits

Queried the lead identifier and title, wearable gesture activation, unintended gestures in daily use, repeated confirmation, accessible switches and recognition across movement ranges. Checked primary author or proceedings texts for separate idle exposure, attempted input denominators, recognition path and who was tested. Excluded product claims, unverified secondary summaries, clinical navigation outcomes and a blocked author PDF from direct calibration. Title and DOI correction or erratum searches did not surface an explanation for the field-rate discrepancy. Check official publication history and corrections independently. No broad novelty claim or systematic search. No proceeding text, figure or dataset redistributed. Rights for any separate reuse of those proceedings remain unverified.

A future human evaluation would need an authorized protocol, acceptable tasks chosen with intended users, explicit cancel and recovery, a route independent of gesture detection, intent independently established before scoring, meaningful idle exposure, setup and wear times, and per-person reporting of prompts, nonresponses, unwanted executions and missed intended commands. Never convert WR-04's enriched idle windows to events per hour. Counts from the cited field research cannot supply response rates for confirmation.
