# Reconstruct the ward chain

Use a clean worksheet and the fictional [initial tasks](../../operations/HA-04/discharges.csv) and [request list](../../operations/HA-03/requests.csv). Keep the [key](answers.md) separate until you have a first attempt.

## 1 · Name the clocks

Draw one line from placement through discharge clearance, both remaining tasks, departure, a wait for cleaning, cleaning and room readiness. Start both tasks at clearance. Mark which instant allows a new placement and why.

## 2 · Separate parallel work

Use I04 at 300 metres. Clearance is minute 650 and both tasks last 50 minutes. Calculate the departure and repeat after halving each duration. Compare the sum of task cuts to the change in departure. Repeat on I03 with 15 and 25 minutes, rounding residual durations upward.

## 3 · Check a shift edge

Use two daily cleaning shifts covering minutes 420–900 and 900–1380. A job must fit entirely inside one shift. Calculate the earliest finish for a 45-minute job whose first possible start is 1335. Then delay the possible start by one minute. Assume neither crew has another reservation. Explain the change.

## 4 · Replay an occupied room

Use nine early requests and all four late requests, standard shifts and the 300 m route. Protect two vacancies until minute 1140. At 1140 prioritize the first two newly arriving late requests, then return to arrival order. Use [the ledger](results/episodes.csv) to find I08 and L20 in the unchanged and combined cases. Verify both episodes respect their room's cleaning times. Within the interval by which room 8 is ready earlier, count later occupancy and later turnover separately.

## 5 · Rebuild the two-by-two comparison

With those first four controls fixed, sum placement minus arrival for every E and L ID. Do this under the original times, discharge changes alone, cleaning changes alone and both. Difference each result from the unchanged total. Subtract both individual savings from the joint saving. Count requests whose placement is strictly after minute 1440.

## 6 · Attempt a fresh build

Start with eight occupied rooms. Process departures in time and visit-ID order. For each, choose the earliest continuous cleaning interval, honoring prior reservations and breaking equal opportunities by crew number. Return a room to the vacancy list at cleaning completion. At each event process all arrivals and returns before assigning rooms in ascending order. Under protection retain two vacancies before 1140. New placements clear after 240 minutes. Keep all later tasks and cleaning unchanged. Advance to the next event until the last room is ready.

Audit your result by summing the queue length multiplied by each interval between event times. Check against the sum of individual waits. Verify that no room is occupied before its previous clean ends and no crew has simultaneous assignments. Compare with the [table](results/comparison.csv) and repeat for 16 early requests, standard shifts and a 900 m route, both pooled and protected.

## 7 · Defend the interpretation

Why does 335 minutes of discharge work removed fail to imply 335 minutes of earlier departure? Why can an earlier room stand vacant while requests wait? What would you need to assess whether either change could preserve quality? Explain how the choice of priority changes whose wait improves.
