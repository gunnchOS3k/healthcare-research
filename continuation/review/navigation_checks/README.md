# Navigation workshop • completing the task

**[Practice a booking](results/booking.html)** · **[Explore language gaps](results/guide.html)** · **[Change a practice visit](results/portal.html)**

[Seven-stage guide](lesson.md) · [Three input files](results/practice.zip) · [Worked answers](key.md) · [Pre-run design](design.md)

Private, AI-assisted exercises • 1 January 2027 UTC. Open any page locally in a browser. Use Tab to reach the skip link, Enter to move to the exercise and Tab to reach the first control. Use arrow keys to change options and Space to select a time. No accounts, free-text fields, external resources, real consent, service requests or appointments.

## PH-05 • Prioritized redesign brief

The earlier best repair sets at three and four hours were steps 1 and 3, then 2 and 4. A crew cannot switch between those plans without discarding completed work. With one crew, **1, 3, 2, 4** minimizes the sum of hours until the four scripted routes first pass. Total waiting falls from **26 to 23 route-hours** compared with numeric step order. The first passing route opens in hour three instead of hour six. All four pass in hour seven under either order.

| Priority and cumulative hours | Repair | Recheck in the booking exercise |
| --- | --- | --- |
| 1 · Hour 1 | Identify the location field | Confirm a visible label, programmatic name and understandable empty-choice error. |
| 3 · Hour 3 | Read the choice | After selecting a time, verify location, time, focus and enlarged text. |
| 2 · Hour 6 | Open schedule | Check error recovery and keyboard-only entry on a narrow view. |
| 4 · Hour 7 | Submit practice request | Check the time in the button name, final focus, absence of any booking and a clean reset. |

The reader flag clears at hour three, zoom at six, keyboard and keyboard plus zoom at seven. Keyboard alone could open at hour four if given priority. This sequence delays that route three hours. Equal weighting of test routes needs actual user input before any prioritization. The fully repaired page avoids deliberate barriers.

[Repair comparison](results/repairs.csv) · [Route cases](results/test_cases.csv) · [Milestones](results/milestones.csv) · [All orders](results/orders.csv). The independent hourly ceiling implies a lower bound of 22 route-hours. No single order reaches it for four routes. **Correction to the design assumption:** with all seven route combinations the same sequence actually attains the bound of 43. The design called the bound unattainable before testing. Only the four-route result supports that description. These hours are fictional repair costs, not how long a person spends online.

## PE-03 • One restored label can split a help contact

Select Arabic, two simulated contacts and **At a local label**. Under No repair, steps 1–3 use one contact, step 4 has a local label and step 5 uses another. The walkthrough reaches all five. Restore Step 2 alone. The remaining gaps at 1, 3 and 5 now require three separate contacts and the guide stops at step 5. Choosing **After two local labels** instead allows one continuous contact across those isolated translated steps.

[Guide comparison](results/guide.csv) · [Five-step language audit](results/language_audit.csv). This is a failure of the constructed disconnect rule. Keep translated labels and test whether help can remain available. The five labels come directly from the previous fixture. The surrounding controls and help messages are in English. A flagged missing label stays missing in the demonstration. No automatic English fallback or actual assistance is provided. Arabic labels use right-to-left direction. Neither the Spanish nor Arabic text has qualified language review. A simulated final step cannot establish comprehension or valid consent.

## PE-05 • Keep a valid, explicit choice

In the rescheduling page, select **Chosen time**, **At confirmation**, and **Let me choose again**. Start the Tuesday example. Select Thursday 14:00 and confirm the review. That time becomes unavailable. Friday 10:00 receives focus but stays unchecked. Select it explicitly, read the new summary and confirm. Choosing **Stop this attempt** instead prevents any simulated submission. Losing both times ends the attempt even with a retry.

[Task audit](results/portal.csv). At confirmation with a withdrawn choice, permitting one retry increases valid completions for the single path from zero to one and reviews from one to two. Blind reuse would attempt the unavailable time. Automatic substitution would attempt a time the person did not choose. Those two failure modes run only in the arithmetic audit. Both original alternatives were checked. The CSV displays Thursday as the starting selection.

[Linked exercise](results/linked.csv). With the minimum-wait order at hour six, two of four routes pass. At two run contacts, the original guide passes three scripted languages. With explicit reselection, six of twelve route-language pairs pass all three tests. Restoring only label two reduces this to four under the disconnect rule. No retry after a withdrawn choice leaves zero pairs. The combinations are logical checks across distinct tasks, with no inference about people or service access.

## What was verified

[Original controls](results/prior.csv) match all 140 pilot rows and 132 lab rows. [Independent checks](independent.py) compare a remaining-work recurrence against all repair orders, replay help sessions and verify both individual and linked outcomes. [Nine tests](test_navigation.py) include identical rebuilt bytes. See [verification](verification.txt).

[Chrome log](browser.log) · [Local browser checks](browser.cjs). Offline Chrome 159 passed keyboard and error paths, selected accessible names, focus return, reset, all 216 guide configurations and 32 interactive time cases at each of 1200 pixels, 320 pixels and 320 pixels with the root text size doubled. No nonlocal requests were observed. These checks cover horizontal document overflow, not every clipping possibility. Enlarging CSS text does not simulate every zoom or device setting. Native selection behavior may vary.

Run here with Python 3.10+ and the standard library. Use a fresh folder for each retained rebuild. The optional last command needs Node, a resolvable local Playwright install and Chrome.

```sh
shasum -a 256 -c inputs.sha256
shasum -a 256 -c audit.sha256
python3 -B independent.py
python3 -B -m unittest discover -v
python3 -B run.py --new repeat
diff -r results repeat
node browser.cjs
```

The local run used the installed Playwright parent directory in NODE_PATH and required approval to open an isolated offline browser. Remaining checks include real assistive technology, feedback from older adults and disabled people with appropriate consent, independent language and cultural review, actual help continuity, service availability and transaction safeguards. No accessibility conformance, real-world reliability or learner mastery is claimed.
