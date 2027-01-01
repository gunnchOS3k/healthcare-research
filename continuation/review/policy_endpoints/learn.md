# Rebuild the policy exercises independently

Extract [three input tables](results/practice.zip) to a fresh private folder. Use a spreadsheet or your own program. Keep a record of assumptions, hand calculations and a case where a shortcut fails. Read the [source comparison](sources.md) and [frozen rules](design.md). Leave other results, reference code and the key closed until you save a first attempt. All inputs are fictional.

## GH-04 • Route comparison

1. **Explore.** In itineraries.csv separate the one-way distance from the number of returns. Draw every leg of v2. Why can the week label in the original file be held fixed only in the control?
2. **Explain.** In separate columns write one sentence each about the one-way cutoffs, the repeat-trip rule, the seven-day period and the measurement convention. List two unresolved exceptions.
3. **Replay.** For each route, change the one-way distance by 0, −1 or +1 km and multiply by twice the number of returns. Mark NSW if at least 100 one way or multiple returns total at least 200. Mark WA for strictly more than 100 one way. Subtract WA from NSW.
4. **Trace.** Start v2 on Saturday, day 0. Move its second return from day 6 to 7. Write every date in the first seven-day window. Then restore day 6 and change the second site and service only.
5. **Reconstruct.** Keep original distances. Single returns stay on day 0. Repeated trips end on day 2, 6 or 7. For three returns the middle one is day 1. Try the same service or a different final service at the same distance. Compute the largest same-service sum in a seven-day window. Apply the general WA condition to a separate one-way measure changed by −1, 0 or +1 km. Keep both flags and their difference.
6. **Stress.** Substitute calendar weeks starting Monday, then pool services in rolling weeks. Record each missed or extra flag against the reference. At v4 vary only the town measure. For v7 tell whether the day 1 journey combines with day 7.
7. **Defend.** Present one itinerary where total distance stays fixed but the screen changes. State why neither screen establishes support or an international ranking.

## HP-01 • Reusing a review

1. **Explore.** For reviews.csv circle every 1 separately. The columns mean the presence of a review record. Identify where treatment and service differ.
2. **Explain.** Use the source excerpts to name the respective US and UK questions. Write which checks depend on text or medium in this invented office. Give one assumption a specialist might challenge.
3. **Replay.** Per notice and jurisdiction, count missing primary evidence alone and under the full checklist, which adds channel and promotion for offers. Flag a missed hold when the primary record is present and anything else is missing.
4. **Trace.** For r6 replace only the offer, retaining email. Start with its old checkmarks. Mark which are linked to text. Compare carrying everything, retaining unchanged evidence, and resetting the entire row.
5. **Reconstruct.** Cross the two jurisdictions with unchanged copy, adding an offer to date-only messages, or replacing existing offers. Use email or switch all messages to SMS. Compare ID carryover, version checks and reset on changed rows. Count required questions, visible gaps, hidden or extra gaps, incomplete messages and falsely complete messages. Show each question separately.
6. **Stress.** Keep copy unchanged and switch to SMS. Does the same number of stale records imply the same number of falsely complete templates in both settings? Try the add-offer branch. Does every hidden gap make an entire row look complete?
7. **Defend.** Explain why a completed review record cannot resolve lawfulness. Describe a change that could require reviewing channel and content together. List evidence for an independent reviewer.

## HP-04 • Settlement period and fixed support

1. **Explore.** Plot six monthly counts in demand.csv. Mark the idle month. Separate the count of visits from paid visits and from payment amounts.
2. **Explain.** Write how a total deficit differs from the sum of period shortfalls. Define what undefined means when some costs have no paid visits.
3. **Replay.** Charge $2,400 monthly plus $12 per encounter. Round paid visits down monthly for unpaid percentages 0, 20, 35 and 100. At $30, $45 and $60 compare immediate or next-month receipt. Start cash at zero. Track paid count, cost, month-six cash, pending receipts, lowest cash, final balance after settlement and minimum fee rounded up to cents.
4. **Trace.** At original demand and 20% unpaid, sum costs and paid visits across months 1–3 and 4–6. Divide cost by paid visits separately and take the larger required price. Compare pooling the schedule and separating all months.
5. **Reconstruct.** Scale demand to 50%, 100% or 150%, rounding visits down per month. Try the four loss rates above with $0, $1,200 or $2,400 monthly support and periods 1, 3 or 6. Use no lag. At $45 record net and shortfalls per period. Find the minimum common fee after support and minimum common monthly support starting from $45. Report full support required, before deducting any existing support. Work in cents.
6. **Stress.** Lower each finite positive minimum by one cent to find the first failing period. At 150% demand, test monthly viability against the total net. At complete denial, distinguish zero residual from positive unpaid cost.
7. **Defend.** Present your result as a fictional budget comparison. Explain why capacity, payer terms and service adoption would need separate evidence.

Save the work, then open [the separate key](answers.md). Test from a blank copy again after explaining any discrepancy. A human assessor must judge the independent reconstruction and defense.
