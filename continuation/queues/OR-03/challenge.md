# Simulate a reminder policy without making contact

Each day in requests.csv has 40 independent booking IDs. A draw at or below 10, 20 or 35 marks an absence under each scenario. No reminder means no slot release. Otherwise use one fictional reminder at 24, 48, 72 or 168 hours. An absent booking releases its slot only if reachable is one and the lead does not exceed window_h. A standby list can fill the first three released slots by ID on each day only if lead is at least the required notice of 24, 48 or 96 hours. All other absent bookings remain empty.

Report average absent, unreachable absent, released, filled and empty slots per day. Contrast daily empties with the no-reminder alternative at matched risk and notice. Use paired simulation limits. Choose the fewest empties, then shortest lead (zero means no reminder). Explain what cannot be inferred about behavior.
