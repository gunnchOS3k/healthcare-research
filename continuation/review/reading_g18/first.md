# Can the receiving team keep the promise?

Private practice • two fictional desks • allow 25 minutes

Use the ten rows in requests.csv. A and B each handle one job at a time. Time starts at hour zero. Work in file order. The duration is uninterrupted service in hours. A new job waits behind every reservation already made at the destination. It can start exactly when the preceding job ends. A service at B must avoid every part of the gap from hour 3 up to hour 6. A job ending at 3 or starting at 6 is allowed.

1. Draw two timelines. Keep all jobs local. Write the next free hour after each reservation. For every job subtract request hour from its start. Total waits by the site that made the request.
2. Redraw both timelines. Only A may send a job. Allow one hour each way, starting as soon as the vehicle is back and the request is known. It returns immediately after delivery. Reserve at the decision time, even for a later departure. Count travel once in wait.
3. A knows all its own transfers immediately. News of B's local reservations arrives two hours after the request at B. At each A decision compare projected arrival to the latest reported end at B, starting from zero. The physical rule sends if arrival is at least the reported end and strictly earlier than local start. Once sent, wait at B if needed. Circle every transfer that fails to start on arrival.
4. Repeat with the same messages plus a staffing check. Require the entire remote service interval starting on arrival to avoid the gap. Does the number of broken promises, total wait or receiving-site burden change? Keep all ten rows.
5. Remove the staffing gap but preserve the two-hour reporting delay. If one apparent opening now fails, find the B request hidden when the decision was made. Add a costless desk check of the actual queue before each eligible transfer, retaining local priority if denied. What changes even if total wait is unchanged?
6. Explain your conclusion aloud. Which measure can improve while someone waits longer? What makes an apparently empty slot different from a guaranteed appointment? What would you need to measure outside the exercise?

First record the initial availability, each decision and its alternative in a blank copy of worksheet.csv. Write down any assumptions. Leave unknown and inapplicable fields distinct. Compare with the separate key only after saving your reconstruction.
