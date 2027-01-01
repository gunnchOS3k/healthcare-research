These frozen case rules are simplified teaching assumptions. The geographic labels identify historical comparisons only. No current policy, legal status, eligibility, benefit, payment or clinical conclusion is being determined.

## GH-04 · Group return trips

Use GH-04/itineraries.csv. The distance is one way in kilometers. Each return trip covers two equal legs on the same day. Use same_week_returns as a fixed count, even when the new dates span more than a week. The NSW exercise flag is one for at least 100 km one way or at least two returns totaling at least 200 km for the same site and service within any seven consecutive dates. The WA exercise flag requires a town-based distance strictly greater than 100 km one way. Assume nearest relevant destinations and omit all other criteria. Report NSW minus WA.

As a control, put every trip in one week at the same site and service, offset both distances together by −1, 0 or +1 km and recompute flags. In the new comparison the residential distance is unchanged and only the town distance varies by those offsets. Begin on Saturday day 0. Use day 0 alone for a single return. For two use 0 and d, and for three use 0, 1 and d. Test d of 2, 6 or 7. Keep service and site fixed or change both on the final trip for multiple returns. Compare the largest rolling matched distance with shortcuts using fixed Monday–Sunday weeks or ignoring site and service. Record missed flags and extra flags. Examine v2 with the same service and zero offset on last days 6 and 7 and check the strict threshold separately.

## HP-01 · Check evidence against versions

Use HP-01/reviews.csv. Each row is an independent fictional email. One means a review record exists. In the US exercise require treatment_checked, and in the UK exercise require service_checked. Both require channel_checked and, when an offer is present, promotion_reviewed. Initially inspect only the purpose field or the full checklist per message. Record visible and overlooked gaps.

For each area test unchanged text, adding an offer to every date-only message or replacing the existing offer text on offer rows. Unaffected rows keep their original text. Independently keep email or switch all messages to SMS. The reference rule invalidates purpose and promotion records on a text change only and channel records on a medium change only. No new evidence is provided. Apply requirements to the final text. Compare matching by ID alone, using the reference rule, and resetting every required field on a row if either its text or its channel changes.

Count questions, visible gaps, hidden reference gaps, extra gaps relative to reference, messages with any visible gap and messages incorrectly appearing complete. Retain a question trace. Compare ID versus version for US offer replacement with email unchanged. Repeat in the other area and with newly added offers.

## HP-04 · Settle accounting periods

Use HP-04/demand.csv. Months stay in order, including zero visits. All money is fictional USD. Each month costs 2,400 plus 12 per visit. First floor scaled monthly visits at 50%, 100% or 150% of the source. Then floor monthly paid units after a 0%, 20%, 35% or 100% denial. As a control use only original demand, no fixed support, fees 30, 45 or 60 per paid unit and collection lag zero or one month. Start at zero and track monthly receipts, cash, pending payments, lowest cash including opening, earned margin and six-month break-even fee.

For the new comparison settle independently starting at month one in periods of one, three or six months. Use every scale and denial with 0, 1,200 or 2,400 monthly availability support. No payment delays or transfer across periods. A single fee per paid visit must cover each period’s total cost after support. Round upward to whole cents. Nonpositive residual requires zero and a positive residual with no paid units makes a common fee impossible. Identify any impossible periods. At fee 45 report total net, count and sum of period deficits without netting surpluses, and the smallest uniform monthly support in cents covering all periods. Compare period lengths at original demand, 20% denial and no support.
