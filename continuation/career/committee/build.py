"""Export a standalone practice ZIP with only prompts and aggregate inputs."""
import csv
import io
from pathlib import Path
import sys
import zipfile

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "center" / "capacity" / "results"
PLANS = {"A":"16-16-first-30", "B":"16-16-last-30", "C":"16-19-first-30", "D":"16-19-last-30"}
PROMPTS = ("START.md", "CHANGE.md", "RESERVE.md")


def records(name):
    with (SOURCE / (name + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def encoded(table):
    target = io.StringIO()
    writer = csv.DictWriter(target, list(table[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
    return target.getvalue().encode()


def clock(minute):
    h, m = divmod(int(minute) % 1440, 60)
    return f"{h:02d}:{m:02d}"


def packet():
    entries = {name:(HERE / "case" / name).read_bytes() for name in PROMPTS}
    days, office, groups = map(records, ("daily", "office", "groups"))
    for label, outage in (("opening",0), ("change",120)):
        work, queues = [], []
        for plan, prefix in PLANS.items():
            key = f"{prefix}-{outage}"
            for d in (d for d in days if d["setting"] == key):
                handoff, = [j for j in office if j["setting"] == key and j["job"] == "desk"
                            and j["day"] == d["day"]]
                work.append(dict(roster=plan, day=int(d["day"])+1,
                                 desk_start=clock(handoff["start"]), desk_end=clock(handoff["end"]),
                                 **{k:d[k] for k in ("cleaning_min", "post_min", "audit_min", "teach_min")}))
            for g in groups:
                if g["setting"] == key and g["group"] != "initial":
                    queues.append(dict(roster=plan, group=g["group"], requests=g["visits"],
                                       wait_min=g["wait_min"]))
        if len(work) != 10 or len(queues) != 8:
            raise ValueError("Unexpected case input count")
        entries[label+"_days.csv"] = encoded(work)
        entries[label+"_queues.csv"] = encoded(queues)
    return entries


def make_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf,"w") as z:
        for name, content in sorted(packet().items()):
            member = zipfile.ZipInfo(name, date_time=(1980,1,1,0,0,0))
            member.create_system = 3
            member.external_attr = 0o100644 << 16
            z.writestr(member, content, compress_type=zipfile.ZIP_STORED)
    return buf.getvalue()


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv)>1 else HERE/"Committee-practice.zip"
    payload = make_zip()
    with path.open("xb") as f:
        f.write(payload)
