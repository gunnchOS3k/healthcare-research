"""Compare local mapped responses with independently read synthetic source tables."""
import csv
import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / "informatics"
EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
PEOPLE = {"sim-a", "sim-b"}
VISITS = {"v1", "v2", "v3"}
SESSION = dict(device_id="sim-imu-01", session_id="lab-12",
               start_utc="2026-01-01T23:55:00Z", recorded_utc="2026-01-02T00:07:10Z",
               minutes=12, packets_per_minute=60)


class Ambiguous(ValueError):
    pass


class Gap(ValueError):
    pass


def require(condition, reason):
    if not condition:
        raise Gap(reason)


def unique(pairs):
    indexed = {}
    for key, value in pairs:
        if key in indexed:
            relation = "identical" if render(indexed[key]) == render(value) else "conflicting"
            raise Ambiguous(f"{relation} duplicate key {key}")
        indexed[key] = value
    return indexed


def read_table(file, columns):
    with file.open(newline="") as f:
        reader = csv.reader(f, strict=True)
        header = next(reader, [])
        unique((name, index) for index, name in enumerate(header))
        require(set(header) == set(columns.split()), "incomplete source header " + file.name)
        output = []
        for line in reader:
            require(len(line) == len(header), "truncated source row " + file.name)
            output.append(dict(zip(header, line)))
        return output


def load(stream, root=ROOT):
    if stream == "visits":
        folder = root / "HI-02" / "inputs"
        return dict(people=read_table(folder/"people.csv", "patient active"),
                    visits=read_table(folder/"visits.csv", "visit patient start end minutes"))
    require(stream in ("A", "B"), "unknown source path")
    folder = root / "HI-05" / "inputs"
    return dict(session=json.loads((folder / "session.json").read_text(), object_pairs_hook=unique),
                windows=read_table(folder / "windows.csv",
                                   "end_min expected_packets received_packets mean_abs_gyro_dps"))


def seconds(text):
    point = datetime.fromisoformat(text.replace("Z", "+00:00"))
    require(point.tzinfo is not None and not point.microsecond, "missing offset or noninteger time")
    delta = point - EPOCH
    return delta.days * 86400 + delta.seconds


def integer(text):
    require(text.isascii() and text.isdigit() and str(int(text)) == text, "invalid integer")
    return int(text)


def source(stream, root=ROOT):
    raw = load(stream, root)
    rows = {}
    if stream == "visits":
        people = unique((p["patient"], p) for p in raw["people"])
        visits = unique((v["visit"], v) for v in raw["visits"])
        require(set(people) == PEOPLE and set(visits) == VISITS, "incomplete visit inventory")
        for key, p in people.items():
            require(p["active"] in ("true", "false"), "invalid active flag")
            rows["Patient/"+key] = dict(active=p["active"] == "true")
        for key, v in visits.items():
            require(v["patient"] in people, "unresolved reference at " + key)
            start, end = seconds(v["start"]), seconds(v["end"])
            minutes = integer(v["minutes"])
            require(end > start and end - start == minutes * 60, "inconsistent duration at " + key)
            rows["Encounter/"+key] = dict(start=start, end=end, patient=v["patient"], minutes=minutes)
        return rows
    session = raw["session"]
    require(render(session) == render(SESSION), "session path does not match local clock and device")
    windows = unique((w["end_min"], w) for w in raw["windows"])
    require(set(windows) == {str(i+1) for i in range(session["minutes"])}, "incomplete window inventory")
    for key, w in windows.items():
        expected, received = integer(w["expected_packets"]), integer(w["received_packets"])
        speed = Decimal(w["mean_abs_gyro_dps"]) if w["mean_abs_gyro_dps"] else None
        require(0 <= received <= expected == session["packets_per_minute"], "packet inventory at " + key)
        require((speed is None) == (received == 0), "incomplete speed path at " + key)
        if speed is not None:
            require(speed.is_finite() and speed >= 0, "invalid speed at " + key)
        rows[key] = dict(speed=speed, received=received, expected=expected)
    return rows


def render(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str, allow_nan=False)


def equal(expected, got):
    if isinstance(expected, Decimal):
        return type(got) in (int, float, Decimal) and expected == Decimal(str(got))
    return type(expected) is type(got) and expected == got


def location(stream, key):
    if stream == "visits":
        return "HI-02/" + ("people.csv" if key.startswith("Patient/") else "visits.csv")
    return "HI-05/windows.csv@lab-12/sim-imu-01"


def compare(identity, response, root=ROOT):
    """The identity is for reporting. No target labels or predicted rows are arguments."""
    series, stream, trial = identity
    status = dict(series=series, stream=stream, trial=trial, status="", source_rows="",
                  observed_rows="", compared_fields=0, changed_fields=0, note="",
                  recurring_rows="", missing_rows="", extra_rows="", missing_fields="", extra_fields="")

    def stop(kind, reason):
        status.update(status=kind, note=reason)
        return status, []

    try:
        truth = source(stream, root)
    except Ambiguous as e:
        return stop("ambiguous", "source " + str(e))
    except FileNotFoundError as e:
        return stop("source_gap", "missing " + Path(e.filename).name)
    except (Gap, ValueError, InvalidOperation, csv.Error, OverflowError) as e:
        return stop("source_gap", str(e))
    status.update(source_rows=len(truth), recurring_rows=len(truth)-len({render(v) for v in truth.values()}))
    if response is None:
        return stop("unavailable", "no observed reply")
    if "error" in response:
        return stop("held", response["error"])
    if "rows" not in response:
        return stop("unavailable", "no mapped projection")
    reply = response["rows"]
    status["observed_rows"] = len(reply)
    try:
        got = unique(reply.items() if isinstance(reply, dict) else reply)
    except Ambiguous as e:
        return stop("ambiguous", "observed " + str(e))
    missing, extra = truth.keys() - got.keys(), got.keys() - truth.keys()
    common = sorted(truth.keys() & got.keys())
    lost, added = [], []
    for key in common:
        if not isinstance(got[key], dict):
            return stop("unpaired", "missing record body " + key)
        lost.extend(key + "." + k for k in sorted(truth[key].keys() - got[key].keys()))
        added.extend(key + "." + k for k in sorted(got[key].keys() - truth[key].keys()))
    status.update(missing_rows="|".join(sorted(missing)), extra_rows="|".join(sorted(extra)),
                  missing_fields="|".join(lost), extra_fields="|".join(added))
    if missing or extra or lost or added:
        return stop("unpaired", "observed inventory differs")
    evidence = []
    for key in common:
        for field, value in sorted(truth[key].items()):
            observed = got[key][field]
            same = equal(value, observed)
            evidence.append(dict(series=series, stream=stream, trial=trial, path=location(stream, key),
                                 row=key, field=field, source=render(value), observed=render(observed),
                                 source_type=type(value).__name__, observed_type=type(observed).__name__,
                                 changed=int(not same)))
    n = sum(r["changed"] for r in evidence)
    status.update(status="changed" if n else "equivalent", changed_fields=n,
                  compared_fields=len(evidence), note="mapped values differ" if n else "mapped fields agree")
    return status, evidence
