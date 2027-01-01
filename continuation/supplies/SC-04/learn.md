# Test a bid score before relying on it

1. Compare equal and double delivery weight for the full year at minimum 85.
2. A has the lowest price and gets 100 price points. It delivers 528 on time across 619 orders.
3. Average its price and delivery points. Confirm 92.65 after rounding in scorecard.csv.
4. Pool monthly counts before dividing. Compare actual delivery points to the minimum, then rank only eligible bids. If the winner differs, verify the minimum is applied to delivery alone.
5. Rebuild both periods from the raw file.
6. Test best-case punctuality for every unknown delivery.
7. Defend whether missing evidence should exclude a bid before opening prices.

Checks. Does doubling delivery give it two thirds of final weight? Which vendor has no unknown records? Does a 100-point minimum allow a winner?
