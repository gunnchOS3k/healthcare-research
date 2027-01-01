"""Replay guard 1.2 and stress only the private, synthetic reconciliation exercise."""
import csv
import hashlib
import json
import shutil
import sys
import tempfile
from collections import Counter
from copy import deepcopy
from pathlib import Path

import reconcile as r

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def save(directory, name, records):
    with (directory / (name+".csv")).open("x", newline="") as f:
        writer = csv.DictWriter(f, list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def verify():
    for item in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = item.split("  ", 1)
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != digest:
            raise ValueError("Frozen input changed " + name)


def replay(guard, harness):
    cases = list(harness.get())
    replies = guard.receive(json.dumps([request for key, request in cases]))
    if len(cases) != len(replies):
        raise RuntimeError("Reply count")
    for (key, request), reply in zip(cases, replies):
        yield key[:3], request, reply
    base = next(msg for key, msg in cases if key[1:3] == ("A", "clean"))
    for name, raw in harness.lexical(base):
        try:
            reply = guard.receive(raw)[0]
        except ValueError as e:
            reply = dict(error="batch held: "+str(e))
        yield ("lexical", "A", name), None, reply


def edit_reference(root, name, stream):
    project = "HI-02" if stream == "visits" else "HI-05"
    folder = root / project / "inputs"
    if name in ("session", "missing_file"):
        missing = "session.json" if name == "session" else "people.csv"
        shutil.copytree(r.ROOT / project / "inputs", folder, ignore=shutil.ignore_patterns(missing))
        return
    shutil.copytree(r.ROOT / project / "inputs", folder)
    if name == "wrong_clock":
        path = folder / "session.json"
        doc = json.loads(path.read_text())
        doc["start_utc"] = "2026-01-01T23:55:01Z"
        path.write_text(json.dumps(doc))
        return
    path = folder / ("visits.csv" if stream == "visits" else "windows.csv")
    records = read(path)
    if name == "orphan":
        records[0]["patient"] = "missing"
    elif name == "short":
        records.pop()
    elif name == "duplicate":
        records.append(records[0])
    elif name == "reused":
        records.append(dict(records[1], patient="sim-a"))
    elif name == "clock":
        records[0]["minutes"] = "21"
    else:
        raise ValueError(name)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, list(records[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)


def probe(guard, message, response, spec, tmp):
    name, stream = spec["probe"], spec["stream"]
    root = r.ROOT
    if spec["stage"] == "reference":
        root = tmp / name
        edit_reference(root, name, stream)
    elif spec["stage"] == "wire":
        entries = message["wire"]["entry"]
        resources = {a["resource"]["id"]:a["resource"] for a in entries}
        if name == "offset":
            resources["v1"]["period"] = dict(start="2026-05-02T04:50:00Z",end="2026-05-02T05:10:00Z")
        elif name == "reordered":
            entries.reverse()
        elif name == "swap":
            a, b = [resources["lab-12-"+i]["valueQuantity"] for i in ("002", "011")]
            a["value"], b["value"] = b["value"], a["value"]
        elif name == "rename":
            item = next(x for x in entries if x["resource"]["id"] == "v3")
            item["fullUrl"] = item["fullUrl"][:-2]+"v4"
            item["resource"]["id"] = "v4"
        else:
            raise ValueError(name)
        response = guard.receive(json.dumps([message]))[0]
    else:
        projection = response["rows"]
        if name == "recurring":
            projection["1"], projection["10"] = projection["10"], projection["1"]
        elif name == "unknown":
            projection["7"]["speed"] = 0
        elif name == "omitted":
            del projection["7"]["speed"]
        elif name == "truncated":
            del projection["10"]
        elif name == "extra":
            projection["13"] = projection["1"]
        elif name == "same_key":
            response["rows"] = list(projection.items()) + [("2", projection["2"])]
        elif name == "conflict":
            response["rows"] = list(projection.items()) + [("Patient/sim-b", dict(active=True))]
        elif name == "boolean":
            projection["Patient/sim-a"]["active"] = 1
        elif name == "no_reply":
            response = None
        else:
            raise ValueError(name)
    return r.compare((spec["stage"], stream, name), response, root)


def build(out, tmp):
    sys.path.insert(0, str(HERE.parent / "guard12"))
    import audit12
    import receiver12
    cases, details, clean = [], [], {}
    for identity, request, response in replay(receiver12, audit12):
        if identity[2] == "clean":
            clean[identity[1]] = request, response
        result, ledger = r.compare(identity, response)
        cases.append(result)
        details.extend(ledger)
    exercises, probe_fields = [], []
    for spec in read(HERE / "probes.csv"):
        request, response = deepcopy(clean[spec["stream"]])
        result, ledger = probe(receiver12, request, response, spec, tmp)
        result.update(expected=spec["expected"], disagreement=int(spec["expected"] != result["status"]))
        exercises.append(result)
        probe_fields.extend(ledger)
    # Join old classifications only after both runs have produced all observations.
    prior = read(HERE.parent/"guard12/results/paired.csv")
    lookup = {(v["series"], v["stream"], v["trial"]): v["v12"] for v in prior}
    if len(cases) != len(lookup) or len(cases) != 102:
        raise RuntimeError("Case inventory changed")
    for row in cases:
        old = lookup[(row["series"], row["stream"], row["trial"])]
        row.update(prior=old, disagreement=int(row["status"] !=
                   {"reject":"held", "match":"equivalent", "mismatch":"changed"}[old]))
    summary = []
    for stream in ("visits", "A", "B", "all"):
        subset = [v for v in cases if stream == "all" or v["stream"] == stream]
        counts = Counter(v["status"] for v in subset)
        summary.append(dict(stream=stream, requests=len(subset), held=counts["held"],
                            equivalent=counts["equivalent"], changed=counts["changed"],
                            compared_fields=sum(x["compared_fields"] for x in subset),
                            changed_fields=sum(x["changed_fields"] for x in subset),
                            disagreements=sum(x["disagreement"] for x in subset)))
    out.mkdir(parents=True, exist_ok=False)
    for name, data in (("cases", cases), ("fields", details), ("changes", [v for v in details if v["changed"]]),
                       ("totals", summary), ("probes", exercises), ("probe_fields", probe_fields)):
        save(out, name, data)


def main(out):
    verify()
    previous = tempfile.tempdir
    try:
        with tempfile.TemporaryDirectory(dir=HERE) as tmp:
            tempfile.tempdir = tmp
            build(out, Path(tmp))
    finally:
        tempfile.tempdir = previous


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv)>1 else HERE / "results")
