# Event completeness

1. Explore. Keep leading zeros in slot numbers.
2. Explain. Two sites can share slot and revision without describing one event.
3. Reproduce. In transport run `python3 -B run.py --output replay` and locate reverse-order rows.
4. Guided rebuild. Make a truth ledger of keys. Compare the projected keys and list all actions for each. Withhold credit if a field is absent.
5. Independent. Rebuild every combination.
6. Extend. Add two identical cancellations. Count payload and conflicts separately.
7. Defend. Distinguish an event decision from final slot status.

## Self-check
1. How many bytes in four complete rows?
2. How many projected keys if site disappears?
3. Does dropping action cause a key collision?
