"""Recreate an answer-free practice archive from the frozen synthetic sources."""
from zipfile import ZipFile,ZipInfo
import run


def build(path):
    run.verify()
    items = {"START_HERE.md":(run.ROOT/"learn.md").read_bytes()}
    for name in ("HC-01/inputs/report.csv","HC-02/inputs/shifts.csv","HC-03/inputs/changes.csv"):
        items[name] = (run.SOURCE/name).read_bytes()
    with ZipFile(path,"x") as archive:
        for name,data in sorted(items.items()):
            entry = ZipInfo(name,(2027,1,1,0,0,0))
            entry.create_system = 3
            entry.external_attr = 0o100644<<16
            archive.writestr(entry,data)


if __name__=="__main__":
    build(run.ROOT/"Practice.zip")
