"""Complete the three functions, then build your own multi-day driver."""
import csv
from pathlib import Path


def next_reset(departed, worker_free, duration):
    """Return two numbers, the reset start and bay ready minute."""
    raise NotImplementedError("Step 1. A worker and the empty bay must both be available.")


def delay(arrival, intake_start, intake_end, bay_start):
    """Elapsed time spent waiting across both queues, excluding service."""
    raise NotImplementedError("Step 2. Add two intervals.")


def tracked_cost(stations, bays, workers, visits):
    """Use the original price assumptions from assumptions.json."""
    raise NotImplementedError("Step 3. Pay each shift once, then add one kit per visit.")


if __name__ == "__main__":
    assert next_reset(11, 16, 5) == (16, 21)
    assert delay(0, 1, 2, 21) == 20
    assert tracked_cost(2, 2, 1, 4) == 1632
    with Path(__file__).with_name("arrivals.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["demand"] == "usual" and r["day"] == "1"]
    print("Checkpoints passed. Usual day 1 has", len(rows), "visits.")
    print("Now sort by numeric arrival and create a fresh event table without importing run.py.")
