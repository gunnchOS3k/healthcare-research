# HI-05 · Independent assignment for an exchange analyst

Build a sender, a receiver and an audit from blank files. This kit supplies windows.csv and session.json. Use these inputs and the agreement below without opening reference code, examples, guides or worked answers. Save the first run before comparing. You may consult the [FHIR R4 specification](https://hl7.org/fhir/R4/observation.html). Use synthetic data only.

## Define the agreement

1. Treat end_min as a one-based slot index starting at the session's start_utc. The start of slot i is the session start plus 60 × (i − 1) seconds. Its inclusive end is the start plus 59 seconds. Use offset-aware times at whole-second precision. Verify that recorded_utc is no earlier than the end of acquisition.
2. Use a FHIR R4 Bundle of type collection. Each entry holds a resource and unique fullUrl equal to `https://example.org/fhir/` plus resource type, slash, then resource id. Put every reference in a Reference object with a reference property containing that full URL. No network lookup or patient is needed.
3. Add one active Device identified by device_id. Create one final Observation per expected minute. Its id is session_id, a hyphen and the three-digit slot number. Its device points to this Device. Use effectivePeriod with start and end. Use code system `https://example.org/fhir/CodeSystem/lab-motion` and local concept `mean-absolute-gyro-x`. CodeableConcept fields use a coding array with one object containing system and code.
4. Add two Observation components using the same local code system. The concepts are `expected-packets` and `received-packets`. Each has a valueInteger. Require the scheduled denominator and a received count from zero to the denominator inclusive. Do not rely on component order.
5. If packets are present, require a finite nonnegative speed and use only valueQuantity with numeric value, unit and code both `deg/s`, and system `http://unitsofmeasure.org`. Zero speed is valid. If no packets arrived, the source speed must be blank and only dataAbsentReason is permitted in place of the result. Use code `unknown` in `http://terminology.hl7.org/CodeSystem/data-absent-reason`.
6. Add a Provenance resource with session_id as id. Its target array references all observation URLs exactly once. Its agent array contains one object whose who points to the Device. Its recorded instant matches the session recording time.
7. The receiver gets only the message and session metadata. It must check identities, normalized times, result choices, packet counts, units and provenance. A separate audit can then consult the original rows. Return recovered rows ordered by slot, including blanks.

## Demonstrate the build

- Implement two writer paths using UTC in one and −06:00 in the other. Reverse resource and packet component order in the second. Write a reader that indexes identifiers and another that reconstructs slots from the clock. Exchange actual serialized JSON across all four combinations. Do not pass source values into a reader.
- Record comparison counts and mismatched fields. On fresh copies, reverse entries, reverse components, remove a missing minute, duplicate an entry, substitute absence for a zero, substitute zero for absence, send both forms, change the UCUM code, change the unit system, remove a clock offset, extend an inclusive end by one second, point to a different device, omit a target, change the agent, move the recording instant one second later, duplicate a component, exceed the count ceiling, change minute 2 to 14.3 and separately change its packet count to 58. Classify rejection, agreement or disagreement with the source.
- Write a short memo. Explain what can pass your receiver but fail your audit, why byte equality is a weak objective, and what evidence would be necessary before a real software exchange.

## New fixture for a blind rebuild

Keep the same agreement. Use a different session, `shift-3`, and device, `demo-2`. Start at `2027-02-28T23:59:30Z`. Recorded time is `2027-03-01T00:02:35Z`. There are three minutes, 60 expected packets each. Use the offset +05:30 in your alternate writer this time.

| Minute | Received | Speed in deg/s |
| --- | ---: | ---: |
| 1 | 60 | 0 |
| 2 | 0 | blank |
| 3 | 54 | 6.3 |

Show the first interval in UTC and the new offset, total packet completeness, the mean of available minute summaries, and the mean if missing were wrongly filled with zero. Then set the last speed to 6.4 without changing its unit. Can the receiving system alone identify the edit? Save your outputs, initial prediction and discrepancy log before opening any answers.
