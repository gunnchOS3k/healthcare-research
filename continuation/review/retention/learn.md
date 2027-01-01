# Three independent inventories • learner edition

Work locally using the supplied design and five CSVs. Use a fresh workbook or program. The identifiers describe fictional roles, task labels, a synthetic logger and fictional vendors. Retain your first attempt. Use one sheet per question. Save an input inventory, assumptions, outcome tables, a plot and an oral brief. No actual permissions are granted.

## 85 · Schedule fields

1. **Explore.** Read tasks.csv and matrix.csv. Mark requested fields for each task and both role profiles. A token means a contact-routing label. Sort fields within a task only. Keep tasks in file order.
2. **Explain.** Sketch two four-minute blocks for one role, separated by two idle minutes. Decide what is needed during each block. Explain separately how an extra field might be counted at work and at rest.
3. **Reproduce.** Display only task requirements. For each minute count visible fields and subtract the required ones that were actually shown. Count missing fields separately. Start with immediate expiry.
4. **Rebuild with guidance.** Let each display linger five minutes. For a field shown on both tasks draw two intervals and merge any overlap. The right edge is excluded. Count a new opening on contact at a common endpoint. Compare with the previous trace.
5. **Rebuild alone.** Recreate every setting in the design. Produce an opening matrix with required, visible, inherited-only and absent names. Report role totals and a combined summary. If excess is negative, check whether a missing field was subtracted as visible.
6. **Extend.** Reverse task order. Explain any difference between active and idle excess. Try a gap exactly as long as persistence, then a minute shorter. Explain why a smaller display can make work impossible.
7. **Defend.** Recommend one display rule conditional on whether openings or field-minutes matter. What does a field-minute measure? What could the task list omit? When does a retained field save an opening without being required during the gap?

## 86 · Local measurements

1. **Explore.** Inspect motion.csv. Group gyro by minute, preserving tick 0 to 3, empty entries and integer zeros. Label logger, minute, tick and absolute angular speed.
2. **Explain.** Compare an explicit report with no ticks observed and a minute without a report. Sketch which data would leave the logger for each of the three formats.
3. **Reproduce.** Calculate the first minute's count, mean and maximum by hand. For each packet use a JSON array, fields in the order shown in the design, separators comma and colon with no spaces. Measure byte length in UTF-8. Write unavailable observations as null.
4. **Rebuild with guidance.** Start with 120 bytes. Transfer a whole minute if it fits and subtract its size. Otherwise skip it and keep scanning. Save remaining capacity after each choice. Later compute a pooled mean from total value divided by observed count.
5. **Rebuild alone.** Run every mode, limit and order. Record packet sizes and a per-minute decision trace. If the complete case does not match your raw mean, check whether you averaged minute means equally. Leave the mean undefined at zero observations.
6. **Extend.** Locate the smallest exact capacity for a complete summary. Test one fewer byte. Compare oldest and newest first. Can an explicit empty minute shift both coverage and the pooled estimate?
7. **Defend.** State which columns stay local for a mean-only objective. Could an identical average hide missing information? Which mode can support peak review? What measurement would be needed to estimate actual bandwidth?

## 87 · Replacement evidence

1. **Explore.** Join commitments.csv and files.csv by vendor and topic. Keep missing files in the review. Read age in days at day zero. An item is only an identifier. A signoff is a fictional yes/no field.
2. **Explain.** Name the separate promise, item, kind, signoff and age requirements. Mark which defects an updated date alone cannot address.
3. **Reproduce.** With a 60-day inclusive limit, compute each qualifying file's last supported day and first unsupported day when no replacement arrives.
4. **Rebuild with guidance.** Make columns for issue, posting and last valid day of one replacement. Try a seven-day posting lag. Check each topic at day 30. Then count every day from zero through 30.
5. **Rebuild alone.** Generate the complete log through day 60. Report a loss once for a vendor that ever loses support after first qualifying. Count every recovery following a supported interval and a gap. Check early, final and boundary dates. If a file gains extra life with slower delivery, recheck the age origin.
6. **Extend.** Compare a signed document already too old on day zero with a missing document. Give one a qualifying replacement per the design. Explain why the two paths differ.
7. **Defend.** Explain why a procurement decision can depend on the full calendar. What do coincident decision dates conceal? What evidence is needed for a real decision? Why might a perfectly documented control still fail?

Score each case separately after saving your work. Give two points each for an accurate baseline, a traceable independent reconstruction, a boundary test, an explicitly bounded recommendation and a successful challenge response. Preserve unresolved questions and arrange for independent feedback. No score establishes professional qualification.
