"""Copy this file beside months.csv. Build a ledger without importing run.py."""
import csv
from pathlib import Path


def read():
    with Path(__file__).with_name("months.csv").open(newline="") as f:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(f)]
    assert [r["month"] for r in rows] == list(range(1, 13))
    return rows


def service(row, plan):
    """Return ordinary earnings and provider expense in cents."""
    raise NotImplementedError("Price one service month. Test process scores 89 and 90.")


def settlement(rows, share, scale):
    """Return the signed annual difference owed to the provider, in cents."""
    raise NotImplementedError("Use member-months and outside spending totals.")


def replay(rows, plan, lag, share, scale):
    closing = 3000000
    payments = [0] * 17  # Use positions 1 to 16 for calendar months.
    ledger = []
    # First assign earnings to service months and payments to later months.
    # Then update cash and pending amounts, even after services end.
    for m in range(1, 17):
        raise NotImplementedError("Append a ledger record and verify the cash identity.")
    return ledger


def compare(rows):
    """Evaluate the per-visit comparator once and every linked scenario."""
    raise NotImplementedError("Summarize, compare with your spreadsheet and export CSVs.")


if __name__ == "__main__":
    rows = read()
    print("Member-months and visits:", sum(r["members"] for r in rows), sum(r["visits"] for r in rows))
    try:
        print("First linked month:", service(rows[0], "linked"))
        print("Default adjustment:", settlement(rows, 50, 100))
        print("Default ledger:", replay(rows, "linked", 3, 50, 100))
        compare(rows)
    except NotImplementedError as task:
        print("Next step:", task)
