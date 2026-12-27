"""Save beside demand.csv. Work through the checkpoints before reading the key."""
import csv
from pathlib import Path

with Path(__file__).with_name("demand.csv").open(encoding="utf8") as file:
    rows = list(csv.DictReader(file))


def forecasts(history):
    # TODO: given 63 earlier counts, return the four predictions in this order.
    return {"lag7": None, "mean7": None, "weekday4": None, "neighbors3": None}


def selected_lags(history, k):
    # TODO: compare total intake during the seven days before each matching weekday.
    return []


def backtest(series):
    # TODO: move forward one day at a time. Return a list of four predictions per date.
    return []


def metrics(actual, predicted):
    # TODO: return (mean absolute error, underforecast percentage, positive shortfall).
    return None


if __name__ == "__main__":
    meadow = [int(r["Meadow"]) for r in rows]
    first = forecasts(meadow[:63])
    checks = [
        ("Calendar", len(meadow), 175),
        ("Prior Monday", first["lag7"], 7),
        ("Previous seven days", round(first["mean7"] or 0, 3), 3.571),
        ("Matched weekdays", selected_lags(meadow[:63], 3), [56, 7, 21]),
        ("Three-match mean", round(first["neighbors3"] or 0, 3), 6.333),
        ("Dates scored", len(backtest(meadow)), 112),
        ("Metric signs", metrics([2, 4], [3, 1]), (2, 50, 3)),
    ]
    for label, value, expected in checks:
        print(label, "OK" if value == expected else f"revisit: got {value}, expected {expected}")
