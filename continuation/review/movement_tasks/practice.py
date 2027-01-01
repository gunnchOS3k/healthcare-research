"""Strip revealing source identifiers and store the lookup separately."""
from collections import defaultdict
import csv
import hashlib
from io import StringIO
from zipfile import ZipFile,ZipInfo
import run


def table(header,rows):
    stream = StringIO(newline="")
    writer = csv.writer(stream,lineterminator="\n")
    writer.writerow(header.split())
    writer.writerows(rows)
    return stream.getvalue().encode()


def build(folder):
    run.verify()
    materials = {"START_HERE.md":(run.ROOT/"lesson.md").read_bytes()}
    key = []
    for project in ("WR-02","WR-03","WR-04"):
        base = run.SOURCE/project/"inputs"
        records = defaultdict(list)
        for original,t,y in run.read(base/"signals.csv"):
            records[original].append((t,y))
        lookup = {name:(truth,n) for name,truth,n in run.read(base/"labels.csv")}
        def fingerprint(name):
            return hashlib.sha256(table("sample value",records[name])).digest()
        masked = []
        for i,original in enumerate(sorted(records,key=fingerprint),1):
            alias = "T%03d"%i
            masked.extend((alias,t,v) for t,v in records[original])
            truth,n = lookup[original]
            group = original.split("-")[0] if project!="WR-02" else "rhythm"
            key.append((project,alias,original,group,truth,n))
        materials[project+"/signals.csv"] = table("trace sample value",masked)
    with ZipFile(folder/"Practice.zip","x") as archive:
        for name,data in sorted(materials.items()):
            spec = ZipInfo(name,(2027,1,1,0,0,0))
            spec.create_system = 3
            spec.external_attr = 0o100644<<16
            archive.writestr(spec,data)
    with (folder/"scoring_key.csv").open("xb") as keyfile:
        keyfile.write(table("project trace original group truth samples",key))


if __name__=="__main__":
    build(run.ROOT)
