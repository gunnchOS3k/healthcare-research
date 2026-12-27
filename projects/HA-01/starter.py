"""Learning scaffold. Copy next to visits.csv from results. Complete one function at a time."""
import csv
import math
import random
import statistics
from pathlib import Path


def load():
    raw = Path(__file__).with_name("visits.csv")
    if not raw.is_file():
        raw = raw.parent / "results" / raw.name
    with raw.open(encoding="utf-8") as f:
        return [(int(r["visit"]), float(r["arrival"]), float(r["intake"]), float(r["observation"]))
                for r in csv.DictReader(f)]


def allocate(visits, stations=2, bays=6):
    """Return {visit: queue_minutes} using two independent resource calendars."""
    # Step 1. Sort by arrival and visit number. Track one availability per station.
    # Step 2. Sort the completed intakes again before assigning bays.
    # Step 3. Carry forward the ten-minute turnover when updating a bay.
    raise NotImplementedError("Build the two queues")


def generate(seed, multiplier=1):
    """Return (visit, arrival, intake, observation) tuples for one random day."""
    rng = random.Random(seed)
    # Start blocks at 0, 120, 360. Stop at 120, 360, 480.
    # Draw a new gap, then draw both durations only if inside the block.
    raise NotImplementedError("Generate the visits")


def compare(days, seed, surge, scale):
    """Return a tuple of difference (bay minus intake), MC standard error, bay % and intake %."""
    # For a surge, append a quarter-rate stream with distinct visit IDs.
    # Reuse the same arrivals and services for both staffing policies.
    raise NotImplementedError("Pair by day before calculating uncertainty")


if __name__ == "__main__":
    fixture = [(1, 0, 12, 30), (2, 1, 5, 40), (3, 2, 6, 35)]
    assert allocate(fixture, 2, 1) == {1: 44, 2: 0, 3: 88}
    day = allocate(load())
    assert len(day) == 28 and math.isclose(statistics.mean(day.values()), 3.706042, abs_tol=0.001)
    print("Queue checks passed. Next compare the three other policies.")

    generated = generate(271828)
    assert len(generated) == 28
    for observed, expected in zip(generated, load()):
        assert len(observed)==4
        assert all(abs(a-b)<0.000001 for a,b in zip(observed, expected))
    print("Day-one arrivals and service times match.")
    mean, error, bay_pct, intake_pct = compare(500, 271828, False, 1)
    for actual, target in zip((mean,error,bay_pct,intake_pct),(-11.807525,0.420274,10.263132,23.048768)):
        assert abs(actual-target)<0.001, (actual, target)
    print("Base case matches. Now try the other mixes and demand levels.")
