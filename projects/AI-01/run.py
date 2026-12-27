"""AI-01. Next-day forecasts on a fictional service calendar. Python 3.9+."""
import argparse
import csv
from datetime import date, timedelta
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUP = {"Meadow": "low", "Harbor": "low", "Central": "high", "Market": "high"}
MODELS = ("lag7", "mean7", "weekday4", "neighbors3")
WARMUP = 63
BLOCK = 28


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if reader.fieldnames != ["date", *GROUP]:
            raise ValueError("Expected a date column and one column per area")
        rows = list(reader)
    if len(rows) != WARMUP + 4 * BLOCK:
        raise ValueError("Expected exactly 175 consecutive days")
    first = date.fromisoformat(rows[0]["date"])
    for i, row in enumerate(rows):
        if None in row or not all(row.values()) or date.fromisoformat(row["date"]) != first + timedelta(days=i):
            raise ValueError("Check dates, order, missing cells and extra fields")
        for area in GROUP:
            row[area] = int(row[area])
            if row[area] < 0:
                raise ValueError("Negative arrivals are not possible")
    return rows


def predict(history, k=3):
    """The caller supplies the past only. Dates are equally spaced days."""
    if len(history) < WARMUP or k not in range(1, 9):
        raise ValueError("Need 63 historical days and 1–8 neighbors")
    recent = sum(history[-7:])
    # Candidate distance compares seven-day totals before each target.
    # More recent candidates come first when distances tie.
    ranking = sorted(range(7, 57, 7),
                     key=lambda j: (abs(recent - sum(history[-j-7:-j])), j))
    chosen = ranking[:k]
    return {"lag7": F(history[-7]), "mean7": F(recent, 7),
            "weekday4": F(sum(history[-j] for j in (7, 14, 21, 28)), 4),
            "neighbors" + str(k): F(sum(history[-j] for j in chosen), k)}, chosen


def score(rows):
    actual = sum(r["actual"] for r in rows)
    gaps = [r["actual"] - r["forecast"] for r in rows]
    loss = sum(map(abs, gaps))
    short = sum(max(0, e) for e in gaps)
    return dict(days=len(rows), actual=actual, mae=F(loss, len(rows)),
                wape_pct=F(100*loss, actual) if actual else "",
                under_days=sum(e > 0 for e in gaps),
                under_pct=F(100 * sum(e > 0 for e in gaps), len(rows)),
                shortfall=short, shortfall_pct=F(100*short, actual) if actual else "",
                bias=F(-sum(gaps), len(rows)))


def backtest(data):
    traces, sensitivity = [], []
    for area, group in GROUP.items():
        y = [r[area] for r in data]
        for t in range(WARMUP, len(y)):
            history = y[t-WARMUP:t]
            estimates, lags = predict(history)
            base = dict(area=area, group=group, origin=data[t-1]["date"],
                        target=data[t]["date"], window=1+(t-WARMUP)//BLOCK, actual=y[t])
            for model, forecast in estimates.items():
                traces.append(dict(**base, model=model, forecast=forecast,
                                   abs_error=abs(y[t]-forecast), shortfall=max(0, y[t]-forecast),
                                   selected_lags=" ".join(map(str, lags)) if model == "neighbors3" else ""))
            for k in (1, 3, 5):
                val = predict(history, k)[0]["neighbors"+str(k)]
                sensitivity.append(dict(**base, k=k, forecast=val))
    summary, windows, robustness = [], [], []
    for group in ("all", "low", "high", *GROUP):
        def selected(r):
            return group in ("all", r["group"], r["area"])
        for model in MODELS:
            subset = [r for r in traces if selected(r) and r["model"] == model]
            summary.append(dict(group=group, model=model, **score(subset)))
            for j in range(1, 5):
                rows = [r for r in subset if r["window"] == j]
                windows.append(dict(group=group, model=model, window=j, **score(rows)))
        for k in (1, 3, 5):
            rows = [r for r in sensitivity if selected(r) and r["k"] == k]
            robustness.append(dict(group=group, k=k, **score(rows)))
    return {"predictions": traces, "summary": summary, "windows": windows, "neighbors": robustness}


def write(tables, directory):
    directory.mkdir(exist_ok=True, parents=True)
    for name, rows in tables.items():
        with (directory / (name + ".csv")).open("w", encoding="utf8", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
            writer.writeheader()
            for row in rows:
                writer.writerow({key: f"{float(v):.6f}" if isinstance(v, F) else v
                                 for key, v in row.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "demand.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "results")
    options = parser.parse_args()
    tables = backtest(read(options.input))
    write(tables, options.output)
    print("Synthetic next-day arrivals. Mean absolute error across 448 area-days")
    for r in tables["summary"][:4]:
        print(r["model"], round(float(r["mae"]), 3))
