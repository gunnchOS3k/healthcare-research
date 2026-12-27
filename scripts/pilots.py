"""Offline teaching cases. See each project README for assumptions and limits."""
import csv
import math
import statistics
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "projects"


def read(case, name):
    with (BASE / case / name).open(encoding="utf8", newline="") as file:
        return list(csv.DictReader(file))


def workforce(rows):
    """Compare pooled exit rates with equal-weight unit standardization."""
    result = []
    units = sorted({r["unit"] for r in rows})
    if len(units) < 2:
        raise ValueError("Two or more units needed")
    for band in ("0-4", "5+"):
        group = [r for r in rows if r["weekly_overtime"] == band]
        if sorted(r["unit"] for r in group) != units:
            raise ValueError("Each unit needs exactly one row per overtime band")
        rates = []
        for unit in units + ["Pooled"]:
            part = [r for r in group if unit == "Pooled" or r["unit"] == unit]
            n, exits, survey, tired = (sum(int(r[key]) for r in part) for key in
                                      ("staff", "voluntary_exits_90d", "respondents", "reported_exhaustion"))
            if not (0 <= exits <= n and 0 <= tired <= survey <= n and survey > 0):
                raise ValueError("Impossible counts")
            rate = 100 * exits / n
            if unit != "Pooled":
                rates.append(rate)
            result.append(dict(unit=unit, weekly_overtime=band, staff=n, exit_pct=rate,
                               equal_mix_exit_pct=statistics.mean(rates) if unit == "Pooled" else "",
                               response_pct=100*survey/n, exhaustion_respondent_pct=100*tired/survey,
                               low_pct=100*tired/n, high_pct=100*(tired+n-survey)/n))
    return result


def quality(rows, target=95, allowance=1):
    """Use total eligible discharges as denominator for both measures."""
    if [int(r["week"]) for r in rows] != list(range(1, 13)):
        raise ValueError("Expected 12 ordered weeks")
    result = []
    for i, phase in enumerate(("baseline", "prompt", "revised")):
        group = rows[i*4:i*4+4]
        for r in group:
            if (r["phase"] != phase or not 0 <= int(r["complete"]) <= int(r["eligible"])
                    or int(r["eligible"]) <= 0 or int(r["total_minutes"]) < 0):
                raise ValueError("Check phase, eligible count or minutes")
        n, complete, minutes = (sum(int(r[k]) for r in group)
                                for k in ("eligible", "complete", "total_minutes"))
        pct, mean = 100 * complete / n, minutes / n
        change = mean - result[0]["mean_min"] if i else 0
        result.append(dict(phase=phase, eligible=n, complete=complete, complete_pct=pct,
                           mean_min=mean, change_min=change, meets_both=(pct >= target and change <= allowance)))
    return result


def wearable(rows, threshold=0.95, batch=4):
    """Review completeness first. Retain genuine zero readings."""
    if not rows or not (0 < threshold <= 1) or batch < 1 or not isinstance(batch, int):
        raise ValueError("Missing windows, invalid completeness threshold or batch size")
    accepted, held = [], []
    for t, r in enumerate(rows, 1):
        expected, received = int(r["expected_packets"]), int(r["received_packets"])
        value = r["mean_abs_gyro_dps"]
        if int(r["end_min"]) != t or not (expected > 0 and 0 <= received <= expected):
            raise ValueError("Missing window or invalid packet count")
        if bool(value) != bool(received) or (value and (not math.isfinite(float(value)) or float(value) < 0)):
            raise ValueError("Packet count and reading disagree")
        (accepted if received/expected >= threshold else held).append(t)
    result = []
    for mode, width in (("live", 1), ("batch", batch)):
        # End-of-session review includes a final partial batch.
        end = [min(len(rows), ((t-1)//width+1)*width) for t in range(1, len(rows)+1)]
        lag = [e-t for t, e in enumerate(end, 1)]
        result.append(dict(mode=mode, threshold_pct=threshold*100, width_min=width,
                           accepted=len(accepted), held=len(held), held_minutes="|".join(map(str, held)),
                           reviews=len(set(end)), mean_lag_min=statistics.mean(lag), max_lag_min=max(lag),
                           max_hold_detection_min=max((lag[t-1] for t in held), default="")))
    return result


def access(rows):
    """ACS period estimates. No imputed trips, individual behavior or care outcomes."""
    result = []
    for row in rows:
        n, mn, x, mx = (int(row["B08201_" + k]) for k in ("E001", "M001", "E002", "M002"))
        if not (0 <= x <= n and n > 0 and min(mn, mx) >= 0):
            raise ValueError("Missing, suppressed or impossible ACS estimates")
        result.append(dict(geography=row["NAME"], households=n, households_moe=mn,
                           no_vehicle=x, no_vehicle_moe=mx, no_vehicle_pct=100*x/n))
    return result


def tables():
    windows = read("DH-01", "windows.csv")
    return {"HW-01": workforce(read("HW-01", "cohorts.csv")),
            "HQ-05": quality(read("HQ-05", "weeks.csv")),
            "DH-01": wearable(windows) + wearable(windows, 0.90),
            "PH-01": access(read("PH-01", "households.csv"))}


def write(folder=BASE):
    for case, rows in tables().items():
        path = folder / case / "results.csv"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            for r in rows:
                writer.writerow({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()})


if __name__ == "__main__":
    write()
