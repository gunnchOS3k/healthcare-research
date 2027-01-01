# PE-02 and HI-04 · Two workflow maps

[Follow a request](index.html#journey) · [Trace a language entry](index.html#forms) · [First attempt](learn.md) · [Answers](answers.md) · [Scope](design.md)

## A change at the desk moves another line

Use **request 2** on day one, clustered appointments, two reviewers. Both routes arrive at minute 19, spend 24 minutes in line, enter the desk at 43, finish at 48 and complete the form at 56. Returning means another 25 minutes in line, five minutes of service, then eight minutes in the review queue. Removing the return completely leaves ten minutes in that last queue. Review takes 13 minutes either way. The two exit clocks are 107 and 79. Saving 23 minutes of queueing and five minutes of service explains all 28 minutes. Counting the form as waiting would overstate queue time.

Now switch to **request 6**, which needs no extra form. In that same scenario its review wait rises by ten minutes. It is the only one of the 60 day-one requests with a longer wait under that change. A network change can alter a person's experience even when their route looks unchanged. The [full 60-day comparison](../../queues/results/PE-02.csv) records 570 longer waits out of 3,600 for this setting. Do not generalize the first day. Check who loses time and whether a shift of scheduled arrival is acceptable before advancing the alternative.

[Each path](paths.csv) stores event minutes from the day's clock and interval lengths. In [changes](changes.csv), setting is reviewers, spacing and reentry after the change. The paired baseline keeps the first two fields and turns reentry on. Each change is after minus before. The last four columns give three queue contributions and desk work. For the same request, the form, intake duration and review work remain fixed. Use the [event-order analysis](../event_order/README.md) to examine exits when appointment times also move.

## A copied field can still be wrong

The [audit](field_audit.csv) records 12 original workflow traces and 40 failure probes, including the four missing-ID controls in the original archive. In v2, retyping replaces Spanish with English at the desk. In v4, simple prefill retains an empty intake language. Confirming a copied entry uses one check on every visit and types Arabic for v4. Identity and route conflicts stop the record before effort is scored. The missing-confirmation probe applies only to confirmed prefill.

Among the four original visits, dual entry requires 23 typed fields, prefill 11 and confirmed prefill 12 plus four checks. The modeled effort advantage over dual entry disappears at 2.75 entry units per check. Neither the check duration nor the consequences of an error were measured. If confirmation is valid, timely and tied to the correct visit, carry confirmed prefill into a separate workflow test. Do not assume that a copied ID proves attribution. The [message replay](../event_order/results/hi.csv) tests out-of-order arrivals and masked visit identity. Language preference is not a proxy for access or understanding.

## Reproduction

From this folder run `python3 -B -m unittest discover -v` and `python3 -B maps.py`. The minute-by-minute implementation is separate from the original event scheduler. It checks all 480 first-day timelines against the archive, every before/after component and all 16 historical HI-04 audit entries. [Input hashes](inputs.sha256) cover the design, raw forms and requests, and both original controls. The optional [browser check](browser.cjs) uses Playwright and local Chrome.

This private classroom exercise uses synthetic inputs only. It was prepared with AI assistance. A second implementation is a software check. No learner, reviewer or participant was assessed, no manuscript was edited and no consent or usability evidence was obtained.
