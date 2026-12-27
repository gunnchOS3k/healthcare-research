"""Copy beside cases.csv. Complete each function before opening the reference."""
import csv
from pathlib import Path


def load():
    days = {}
    with Path(__file__).with_name("cases.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            d = int(r["day"])
            cases = days.setdefault(d, [])
            assert int(r["position"]) == len(cases) + 1
            cases.append((int(r["procedure_min"]), int(r["recovery_min"])))
    return days


def play(cases, beds, buffer):
    """Return (daily metrics dict, list of case event dicts)."""
    ready = 0
    free = [0] * beds
    events = []
    for i, (duration, recovery) in enumerate(cases):
        plan = i * (80 + buffer)
        # Compute proposed start. Handle cutoff first and lateness second.
        # Only a completed case advances the room and one bed clock.
        raise NotImplementedError("Record a booking before moving to the next.")
    # Aggregate the events and include the final cleanup.
    raise NotImplementedError("Return the daily outcome and event log.")


def score(rows, weight):
    """Combine totals before dividing by scheduled count."""
    raise NotImplementedError("Check how each cancellation enters the numerator.")


def compare(days):
    """Loop over pairing, beds and buffer. Retain day-level rows for comparison."""
    raise NotImplementedError("Rank buffers within each combination. Export tables.")


if __name__ == "__main__":
    days = load()
    print("Days and bookings:", len(days), sum(map(len, days.values())))
    print("First list:", days[1])
    try:
        print(play(days[1], 1, 0))
        compare(days)
    except NotImplementedError as task:
        print("Next step:", task)
