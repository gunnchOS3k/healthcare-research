# Independent practice · Arrival and availability

Choose one track. Start a blank worksheet or local script and use only the linked fictional inputs and [rules](design.md). Preserve a first prediction, calculations, a failed check and your corrected interpretation. Make your own report before consulting the worked answers.

## 61 · HI-01 · Reconcile a slot dashboard

1. **Explore.** Predict whether two reports showing the same attendance total must agree on the slots. List the minimum fields needed to investigate.
2. **Explain.** Read [slots](../../informatics/HI-01/inputs/slots.csv) and [visits](../../informatics/HI-01/inputs/visits.csv). Identify the booking denominator, the encounter key and the separate imported flag. Draw each link from field to total. Why would the subject key alone be unsafe?
3. **Trace.** Convert all start and end instants to UTC and verify elapsed minutes. With zero delay, which visits have arrived at 05:10, 10:45 and 14:01 UTC on May 2? At the final time compare imported and linked positives by slot.
4. **Guided rebuild.** At 14:01 add one minute to the feed delay. Count supported slots, pending slots and the range of possible documented links. Reset the delay and replace s4's blank with v1. Collapse repeated pending keys before deriving the new upper bound.
5. **Rebuild independently.** For all 72 snapshot combinations preserve one trace for every slot. Freeze the report before looking up the original references. Compare an exchange of s1 and s2 links with the original at 14:01. Which quantities expose the error?
6. **Test.** In separate copies remove v2, deliver v1 twice and point s4 at an unknown key. Also try a period without any bookings and a twenty-minute visit with a recorded length of 21 minutes. Decide which values to withhold.
7. **Defend.** Give a 60-second recommendation about which source supports the documented-link count. State a case where even that rule can fail and the missing evidence needed to investigate.

## 62 · AI-02 · Which records were available?

1. **Explore.** Read the [events table](../../forecast/AI-02/inputs/events.csv). Each day has ten fictional departures. The target is a later repeat administrative record. Predict what happens if a model can use the future reconciliation flag at departure.
2. **Explain.** Mark departure, final label and reconciliation flag on one timeline. On day 151, find the last mature departure under delays of 31 and 45 days. Which dates enter a 90-day mature window? Which in the immediately preceding 90 days remain pending?
3. **Trace.** Start with the original control. Fit days 1–120 using the queue band only, then add the forbidden future flag. Group rows and divide the positive count plus one by group size plus two. With estimates fixed, score days 151–230 and 231–300 separately. Compare average squared errors.
4. **Guided rebuild.** With seven-day refits and 31-day label release, use the first 90-day mature window. Compute band-zero probability. Now use the preceding 90 days and compare dropping pending labels, imputing zero and reading outcomes too early. Separate training-field errors from the future scoring feature.
5. **Rebuild independently.** Use both refit frequencies, both label delays and all five procedures. Keep the calendar anchored on day 151. At each refit save its training range and group counts. Score each departure once in its original window. Calculate squared error, mean forecast minus observed share and absolute calibration error weighted by bin size. Plot observed versus predicted rates for occupied tenths.
6. **Test.** At day 151 and delay 31, flip only labels on departure days 121 onward. Which first-fit weights can change? Where does probability 0.10 fall? Which weekly fit applies on day 231?
7. **Defend.** A reviewer proposes the method with the smallest error. Explain why a timing audit can disqualify it. State the difference between a pending exposure and a distinct scoring record and one piece of external evidence required for interpretation.

## 63 · AI-03 · Are the same days being compared?

1. **Explore.** Inspect [demand by area](../../forecast/AI-03/inputs/areas.csv). Count scheduled weekdays in each area. Predict whether the area missing most often must also have the largest sum of positive shortfalls.
2. **Explain.** For Atlas and Cove on day 29 list the prior four matching weekdays. Find each mean, a strict miss indicator and the positive shortfall. Explain how to handle an exact tie and an unlisted date.
3. **Trace.** Use weeks 5–16. Keep updating forecasts only after each day is observed. Tabulate weekly counts of scored days, misses and positive shortfalls by area. Compute the Atlas minus Cove gap in percentage points using all scheduled days, then only the first weekday in each week.
4. **Guided rebuild.** Group weeks 5–6, 7–8 and so on into six pairs. For each two-week block calculate twice Atlas misses minus seven times Cove misses. Why is 168 the denominator on the all-days comparison? Draw six blocks with replacement. Enumerate all ordered draws, sort the resulting gaps and select nearest ranks for 2.5% and 97.5%.
5. **Rebuild independently.** Repeat for each history length, time window, calendar, block size and area pair. For many ordered draws start with one way to reach total zero. At each draw add every block to every subtotal and sum multiplicities of equal outcomes. Use the same draw for both areas. Plot per-area limits and preserve paired comparisons separately.
6. **Test.** Omit week 16 only from scoring in the first Atlas–Cove comparison. Recalculate both denominators. Then try every omitted week in turn. What happens to the comparison on the common day? Why can three four-week blocks be fragile?
7. **Defend.** A committee wants to rank service areas using miss frequency alone. Present the strongest counterexample, one source of uncertainty and a further input required to interpret a service difference.
