# Assessor key · Local exchange

## 1 · Separate the questions

The first arrow asks whether the reader can extract a message under stated rules. The second asks whether the projected fields agree with the keyed reference. Two readers can faithfully preserve the same substitution. Exchanging entire records preserves the collection of values. It changes which identity owns them.

## 2 · Inventory

Each motion file has one device, twelve observations and a provenance resource with twelve unique targets. A lists the device first and observations in increasing order. B starts with provenance and includes the observations in reverse order. Component order also differs. The visit file has two patients and three encounters. A packet count is an integer, a speed is a numeric quantity or an explicit unknown and an active flag is a Boolean. Do not substitute numeric zero for false.

## 3 · Hand check

The device is sim-imu-01. Session lab-12 starts at 23:55 UTC on 1 January 2026. Its second minute runs from 23:56:00 through 23:56:59 UTC. Observation lab-12-002 records 59 of 60 packets and 14.2 degrees per second. Minute 7 received zero packets and has explicit unknown speed. Minute 10 received 60 and has measured speed zero. Visit v1 starts at 04:50 UTC on 2 May 2026 and ends at 05:10 UTC. Applying the −05:00 offset crosses midnight for its start. The UTC second values are 1777697400 and 1777698600. Their difference is 1,200 seconds or 20 minutes. Patient sim-b retains Boolean false.

## 4 · Reader and reference checks

A clean motion message yields twelve rows and 36 compared cells. The visit collection yields five rows and 14 compared cells. Keys define alignment and are separate from these counts. A valid timestamp written with an equivalent offset can represent the same instant. A duplicate provenance target leaves another observation uncovered. A value encoded as 60.0 is held for a packet field by the local integer-token rule, whereas decimal numeric quantities follow different rules. A held message contributes no evidence of field equality.

## 5 · Matched interventions

|Intervention|Source differences|Which shortcuts miss them|
|---|---|---|
|Speed 2 and 11|Two speeds, 14.2 and 16.4, exchange minutes. Both rows report 59 packets.|Both column and whole-row checks.|
|Speed 2 and 3|Two speeds, 14.2 and 18, exchange minutes. Received counts 59 and 57 stay in place.|Only columns. Whole rows now pair speeds with different counts.|
|Payload 2 and 3|Two speed and two received fields change.|Both. Whole rows survive with opposite identifiers.|
|Subject v1 and v2|Two patient links move while clocks and lengths stay in place.|Only columns.|
|Payload v1 and v2|Two patient links, two starts, two ends and two durations change.|Both.|

Minutes 1 and 10 contain identical values. Swapping those measurements is a useful negative control. Neither guard nor source comparison can distinguish two identical projected observations exchanged while their keys stay fixed. This does not authenticate an upstream history.

## 6 · Enumeration and independent arithmetic

There are 12 × 11 / 2 = 66 complete payload pairs and 11 × 10 / 2 = 55 measured speed pairs per writer. Excluding the single repeated pair leaves 65 and 54 genuine differences. Five measured windows received 60 packets, two received 59 and two received 55. The other measured counts appear once. Equal received counts therefore form 10 + 1 + 1 = 12 pairs. Remove the repeated zero-speed pair. Exactly 11 changed speed exchanges preserve complete rows without identifiers. This check uses no receiver output.

Per motion writer, 66 + 55 + 6 = 127 interventions. Visit interventions add 11, yielding 265. There are eight holds, ten matches and 247 source differences. Of the changed messages, 244 retain identical column collections and 156 retain identical unordered rows. The two balanced packet changes and one balanced clock change preserve relevant sums while altering column contents. Inspect [individual changes](results/cells.csv) and [summaries](results/summary.csv). The 102 historical cases are separate controls.

## 7 · What earns credit in a defense

A strong explanation identifies the reader's boundary, the comparison rule, loss of identity and the role of the independent source. Two encodings test order handling but cannot double the number of sampled windows. A perfect result on the known rules may reflect those rules alone. An independent evaluator should use unseen sources with credible required fields, judge holds before seeing the outputs and assess separately maintained receivers. A real rollout or publication decision also needs separate review and authorization.
