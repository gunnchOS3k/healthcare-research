# Synthetic finance pilots

See protocol.md for fictional terms. Rebuild in a fresh directory with `python3 -Bm unittest discover -v` or export via `python3 -B run.py --output /path/to/new/folder`. Standard Python 3.9+. The three populations are unrelated. Each independent kit contains challenge.md and its input CSV only.

## Data dictionary

* HF-03 settings specify daily filing slots, priority and payment lag. Generate the denied fixture with generate.py to standard output. Day is denial day, amount is original dollars, delay is days to decision after filing and success is binary. Trace paid day zero means no receipt. Aging buckets are dollars at elapsed age 60. There is no write-off schedule.
* HF-04 settings specify demand multiplier, response case and annual cap. Booking columns count channel groups and their missed appointments. Annual ratios are USD per additional expected attendance with −1 for undefined. The outreach ledger stores gains in hundredths. Fit flags are one for affordable. This is separate from OR-03 standby replacement and cannot demonstrate G09 community reach.
* VC-02 settings give spending shock per member, minimum savings gate, upside and downside fractions, separate monthly member fee, annual expense and settlement lag. Inputs pair monthly member counts and total benchmark and service dollars. Negative ceiling means even zero expense does not cover loss. Unpaid net includes remaining settlement and fees. G04 integration would require validated common activity and contractual definitions.

All results are decision exercises. No recommendations about actual contracts, healthcare or investments are intended.
