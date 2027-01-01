# How to use the independent workshops

**Choose just one decision.** [Extract the collection](Independent-workshops.zip) into a new private folder and open index.html. Alternatively use the [local catalog](index.html) to download one packet. The catalog contains 139 follow-up exercises covering all 120 projects. Several exercises share a packet, so there are 71 folders. The [original practice collection](../Independent-practice.zip) remains separate.

1. Search for a project ID or a topic. Record the project and exercise name in a separate copy of [the blank log](attempts.csv). For example, search HA-01 and choose Holding. Predict how a limited waiting area might affect the comparison before working through the queue. If a lesson includes a masked sample, keep the first count separate before inspecting any other evidence.
2. Open the named instructions. Set out the two options, the unit of observation and the time when the decision must be made. Trace one record by hand, then build the comparison using a new worksheet or script. Keep the unmodified inputs.
3. Save the attempt. Use the [seven-stage rubric](rubric.md) to mark where you needed help. Change a single assumption, retain the new result even if inconclusive and explain which outside evidence could overturn the decision. Keep the explanation, corrections and any scores outside the research collection.
4. Only after that attempt, use the [study room](../../labs/index.html) and select the matching exercise. Compare both settings and units before checking the difference. The [packet register](packets.csv) identifies the study folder, the first instruction file and the exact packet fingerprint. Instructor solutions remain in the original study folders. No personal data, employer data or real patient information is needed.

## What was checked

The offline collection includes raw or bounded study inputs, masked exercises, instructions, a starter input reader for one reconstruction, and the common rubric. References printed inside source cards can be read offline. Files are teaching materials, with no permission implied for redistribution. A correct worked pair cannot validate a whole model, certify someone’s independence or establish that a recommendation works in practice.

Review notes for the new packets cover [operations and finance](../core_packets/README.md), [field decisions](../field_packets/README.md), [service choices](../service_packets/README.md), [access and administration](../applied_guides/README.md) and [technical exercises](../technical_guides/README.md). Earlier standalone packets remain available. Use the [test suite](test_index.py) and [offline browser check](../../audit/workshops.cjs) to inspect the collection.

From the continuation directory, run `python3 -B learning/workshops/catalog.py` for a read-only byte comparison, followed by `python3 -B -m unittest discover -s learning/workshops`. Use the catalog's `--write` option only for a reviewed input change. Regenerate the study room, candidate comparisons and acceptance records together whenever changing an exercise. Keep any filled log outside these folders.
