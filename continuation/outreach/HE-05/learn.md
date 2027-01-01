# A phone workshop

1. Explore. Open workshop.html in outreach. Work through the three cards.
2. Explain. Decimal kilobytes times eight gives kilobits. At 100 kbps a 75 kB page transfers in six seconds. Setup raises the total to eight.
3. Reproduce. Run `python3 -B run.py --output replay` in outreach. Locate the 35-second schedule retry in fallback.csv.
4. Guided rebuild. Calculate setup and full transfer first. Add half a transfer, another setup and the retry pause only where specified. Treat no connection as blocked.
5. Independent. Use tasks.csv to recreate the cases. Keep actual workshop observations separate.
6. Extend. Double setup time. Recheck the two formats.
7. Defend. Propose a fallback available without mobile data or a printer.

## Self-check
1. At 100 kbps what does the standard schedule cost in seconds without interruption?
2. What happens on retry at 35 seconds?
3. Can compact design cover total loss of service?
