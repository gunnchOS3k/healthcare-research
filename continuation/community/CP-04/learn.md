# CP-04 • Who accepted the referral?

1. **Explore.** Compare the two directory-age limits under 120 work minutes.
2. **Explain.** For Q2, unit B has a 48-day record. Under the 90-day limit it rejects at minute 40. Unit C accepts 115 minutes later. The total is 155 minutes. A 30-day filter skips B without spending reply time.
3. **Reproduce.** Run `python3 -B run.py --output check` from community. Filter check/trace.csv to Q2.
4. **Guided rebuild.** Match first and backup to unit. In the baseline ignore age and try only the first. Otherwise skip units older than the limit. Always require exact group and language. Add delay for each attempted contact. Stop at a yes with named owner even if late. After failure try the backup if enabled. A missing reply owner leaves responsibility unconfirmed. Check that timely, late and unresolved sum to ten.
5. **Alone.** Use only the fictional tables and assignment.
6. **Extend.** Replace the age limit with 100. Check Q4 first. Keep invented inputs separate from public names.
7. **Defend.** Explain which case a strict freshness rule newly misses.

Check yourself. Does sending prove acceptance? Which clock governs Q2? What happens when delay equals the limit?
