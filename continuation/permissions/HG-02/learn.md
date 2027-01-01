# What can stay local?
1. Explore. Compare summary and rounded summary for coverage. Predict which error each could conceal.
2. Explain. Minute one has 35 total across four readings. Its mean is 8.75. Minute two has four measured zeros. Minute four has no observations.
3. Reproduce. Run `python3 -B run.py motion-copy` in permissions. Compare HG-02.csv and HG-02-trace.csv.
4. Guided rebuild. Keep the minute key even when values are absent. Sum count times mean over nonempty minutes, then divide by the total count. If payload sizes differ check key names, spaces and decimal formatting.
5. Alone. Rebuild five representations at three levels of detail.
6. Extend. Test an additional sensor and ask whether a minute number alone still identifies a row.
7. Defend. Explain why a smaller record may still reveal patterns.

Check yourself. What is the overall mean? Does summary preserve peaks? Is the smallest payload sufficient for coverage?
