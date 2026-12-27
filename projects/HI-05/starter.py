"""Complete each function in your own copy. Python 3.9+, no packages required."""
import csv
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

HOME=Path(__file__).resolve().parent
with (HOME/"windows.csv").open(encoding="utf8", newline="") as handle:
    rows=list(csv.DictReader(handle))
session=json.loads((HOME/"session.json").read_text(encoding="utf8"))


def number(row):
    """Return a float, including 0.0, or None when speed is blank."""
    raise NotImplementedError


def period(slot):
    """Return start and last included whole second as a pair of UTC strings ending in Z."""
    raise NotImplementedError


def choice(row):
    """Return a dict containing the selected quantity or absence reason."""
    raise NotImplementedError


def send(data):
    """Return serialized JSON for one complete collection."""
    raise NotImplementedError


def receive(payload):
    """Return ordered (slot, expected, received, speed_or_None) tuples. Reject invalid messages."""
    raise NotImplementedError


def check(label, compute, wanted):
    try:
        actual=compute()
    except NotImplementedError:
        print(label, "ready for your code")
        return
    print(label, "OK" if actual==wanted else f"check your result {actual!r}")


if __name__=="__main__":
    check("Zero",lambda:number(rows[0]),0.0)
    check("Gap",lambda:number(rows[6]),None)
    check("Midnight",lambda:period(6),("2026-01-02T00:00:00Z","2026-01-02T00:00:59Z"))
    check("Quantity",lambda:choice(rows[1])["valueQuantity"]["value"],14.2)
    check("Absence",lambda:choice(rows[6])["dataAbsentReason"]["coding"][0]["code"],"unknown")
    check("Coverage",lambda:len(json.loads(send(rows))["entry"]),14)
    check("Recovered minute",lambda:receive(send(rows))[3],(4,60,40,11.7))
    check("Packet total",lambda:sum(x[2] for x in receive(send(rows))),625)
