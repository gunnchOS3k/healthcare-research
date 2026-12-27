"""Practice in a new folder beside clean.csv and faults.csv."""
import csv
from pathlib import Path


def read(name):
    with Path(__file__).with_name(name).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def scheduled(seq):
    # Return planned milliseconds since the start.
    raise NotImplementedError("calculate the expected time")


def edit(packets,plan,active):
    # Each packet is (seq, time_ms, value, unit). Plan is one faults.csv dictionary.
    # Active is a set containing any of clock, gap, copy and unit.
    raise NotImplementedError("apply the selected faults")


def inspect(rows,rule):
    # Return a set of alarms and the credited count. Do not look up the plan here.
    raise NotImplementedError("separate alarms from usable counts")


def truth(packets,plan,active):
    # Derive a set of actual faults and the valid count directly from the source.
    raise NotImplementedError("score independently from the edit log")


def practice():
    clean=read("clean.csv")
    plan=read("faults.csv")[0]
    first=[(int(r["seq"]),int(r["time_ms"]),float(r["value"]),r["unit"]) for r in clean[:10]]
    assert scheduled(8)==51000
    print("Timing matches")
    active={"clock","gap","copy","unit"}
    rows=edit(first,plan,active)
    assert len(rows)==10 and rows[0][1]==9007
    print("First replay matches")
    assert inspect(rows,"rows")== (set(),10)
    assert inspect(rows,"strict")==({"clock","gap","unit","copy"},6)
    assert inspect(rows,"reconcile")==({"gap","unit","copy"},8)
    print("Alarm and coverage checks match")
    assert truth(first,plan,active)==({"gap","unit","copy"},8)
    print("Now replay every scenario, including empty minutes, and summarize.")


if __name__=="__main__":
    try:
        practice()
    except NotImplementedError as e:
        print("Next step:",e)
