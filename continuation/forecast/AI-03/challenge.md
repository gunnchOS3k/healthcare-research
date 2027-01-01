# Service-area replay

Use areas.csv. Treat unlisted site days as closed. Forecast each open day in weeks 5–16 and 17–28 separately using either one or four prior matching weekdays from the same site. Average without rounding and update only after observing each day. Report frequency of actual demand strictly exceeding forecast and sum positive shortfalls by window, rule and site.

Compare Wilson 95% bounds with whole-week resampling. Use random.Random(12003) and 1,000 draws of twelve randrange(12) indices with replacement, reusing draws across sites. Sort and take one-based positions 25 and 975. Rank frequencies and lower resampled limits descending with alphabetical ties. Explain reversals.
